import logging
from uuid import uuid4
from django.db.models import Count, Exists, OuterRef, Prefetch, Sum, Value
from rest_framework import generics, status
from django.db import transaction
from utils.choices import MediaType, VisibilityType, ActionType
from utils.pagination import BasePagination
from utils.response import success_response, error_response
from .models import (
    Activity,
    ActivityLike,
    ActivityRoute,
    ActivityMedia,
    Comments,
    Follower,
    FollowerHistory,
)
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from collections import Counter
import re
from django.shortcuts import get_object_or_404
from django.db.models.functions import Coalesce
from wcc_auth_service.jwt_auth.authentication import CustomJWTAuthentication
from utils.notification_thread import send_notification_async
from utils.notification_utils.notification_types import NotificationType
from utils.storages import (
    S3ActivityStorage,
    get_activity_image_url,
    get_profile_image_url,
)
from utils.notification_utils.templates import (
    post_liked_notification,
    post_commented_notification,
    comment_replied_notification,
    user_followed_notification,
)

from .serializers import (
    CreatePostSerializer,
    CreatePostResponseSerializer,
    SaveLiveActivitySerializer,
    CommunityPulseSerializer,
    UpdatePostSerializer,
    CommunityPostImageUploadSerializer,
    CommunityPostImageUpdateSerializer,
    CreateCommentSerializer,
    CommentResponseSerializer,
    LikedBySerializer,
    FollowingListSerializer,
    FollowersListSerializer,
)

logger = logging.getLogger(__name__)


class CreatePostView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreatePostSerializer(
            data=request.data,
            context={"request": request},
        )

        if not serializer.is_valid():
            return error_response(
                message="Validation failed.",
                errors=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        activity = serializer.save()

        return success_response(
            message="Community post created successfully.",
            data=CreatePostResponseSerializer(
                activity,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )


class CommunityPulseView(generics.ListAPIView):
    serializer_class = CommunityPulseSerializer
    pagination_class = BasePagination
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        user = self.request.user

        queryset = (
            Activity.objects
            .filter(
                deleted_at__isnull=True,
                mute_activity=False,
            )
            .select_related(
                "user",
                "sports_category",
            )
            .prefetch_related(
                "media",
                Prefetch(
                    "routes",
                    queryset=ActivityRoute.objects.order_by("sequence"),
                ),
            )
            .annotate(
                likes_count=Count("likes", distinct=True),
                comments_count=Count("comments", distinct=True),
                is_liked=Exists(
                    ActivityLike.objects.filter(
                        activity=OuterRef("pk"),
                        friend=user,
                    )
                ),
            )
            .order_by("-created_at", "-id")
        )

        return queryset


class UpdatePostView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, post_id):
        activity = Activity.objects.filter(
            id=post_id,
            deleted_at__isnull=True,
        ).first()

        if not activity:
            return error_response(
                message="Community post not found.",
                status=status.HTTP_404_NOT_FOUND,
            )

        if activity.user_id != request.user.id:
            return error_response(
                message="You do not have permission to update this post.",
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = UpdatePostSerializer(
            activity,
            data=request.data,
            partial=True,
            context={"request": request},
        )

        if not serializer.is_valid():
            return error_response(
                message="Validation failed.",
                errors=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        activity = serializer.save()

        return success_response(
            message="Community post updated successfully.",
            data=CreatePostResponseSerializer(
                activity,
                context={"request": request},
            ).data,
            status=status.HTTP_200_OK,
        )


class DeletePostView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, post_id, *args, **kwargs):
        try:
            activity = Activity.objects.get(
                id=post_id,
                deleted_at__isnull=True,
            )
        except Activity.DoesNotExist:
            return error_response(
                message="Post not found.",
                status=status.HTTP_404_NOT_FOUND,
            )

        if activity.user != request.user:
            raise PermissionDenied(
                "You do not have permission to delete this post."
            )

        activity.deleted_at = timezone.now()
        activity.save(update_fields=["deleted_at"])

        return success_response(
            message="Post deleted successfully.",
            status=status.HTTP_200_OK,
        )


class SaveLiveActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = SaveLiveActivitySerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        activity = serializer.save(user=request.user)

        return success_response(
            data={
                "id": activity.id,
                "title": activity.title,
                "caption": activity.description,
                "sportsCategory": activity.sports_category_id,
                "visibilityType": activity.visibility_type,
                "muteActivity": activity.mute_activity,
                "hideCalories": activity.hide_calories,
                "hidePace": activity.hide_pace,
                "hideSpeed": activity.hide_speed,
                "hideStartTime": activity.hide_start_time,
                "distance": activity.distance,
                "routeMap": activity.route_map,
            },
            status=status.HTTP_201_CREATED,
        )


class CommunityPostImageUploadAPIView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    @transaction.atomic
    def post(self, request):
        serializer = CommunityPostImageUploadSerializer(
            data=request.data,
            context={"request": request},
        )

        if not serializer.is_valid():
            return error_response(
                message="Validation failed.",
                errors=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        activity = Activity.objects.select_for_update().filter(
            id=serializer.validated_data["activity"].id,
            user=request.user,
            deleted_at__isnull=True,
        ).first()

        if not activity:
            return error_response(
                message="Post not found.",
                status=status.HTTP_404_NOT_FOUND,
            )

        image_exists = ActivityMedia.objects.filter(
            activity=activity,
            type=MediaType.IMAGE,
            deleted_at__isnull=True,
        ).exists()

        if image_exists:
            return error_response(
                message=(
                    "An image already exists for this post. "
                    "Use the image update API to replace it."
                ),
                status=status.HTTP_409_CONFLICT,
            )

        image = serializer.validated_data["image"]
        extension = image.name.rsplit(".", 1)[-1].lower()
        file_name = f"community-posts/{uuid4()}.{extension}"

        storage = S3ActivityStorage()

        try:
            file_path = storage.save(file_name, image)
        except Exception:
            logger.exception(
                "Failed to upload community post image to S3."
            )
            return error_response(
                message="Failed to upload image. Please try again.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            document = ActivityMedia.objects.create(
                activity=activity,
                url_link=file_path,
                type=MediaType.IMAGE,
            )
        except Exception:
            try:
                storage.delete(file_path)
            except Exception:
                logger.exception(
                    "Failed to clean up uploaded community post image: %s",
                    file_path,
                )
            raise

        return success_response(
            message="Community post image uploaded successfully.",
            data={
                "imageId": document.id,
                "postId": activity.id,
                "imageUrl": get_activity_image_url(file_path),
            },
            status=status.HTTP_201_CREATED,
        )


class CommunityPostImageUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    @transaction.atomic
    def patch(self, request, image_id):
        serializer = CommunityPostImageUpdateSerializer(
            data=request.data,
        )

        if not serializer.is_valid():
            return error_response(
                message="Validation failed.",
                errors=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        document = ActivityMedia.objects.select_for_update().filter(
            id=image_id,
            type=MediaType.IMAGE,
            deleted_at__isnull=True,
            activity__user=request.user,
            activity__deleted_at__isnull=True,
        ).first()

        if not document:
            return error_response(
                message="Post image not found.",
                status=status.HTTP_404_NOT_FOUND,
            )

        image = serializer.validated_data["image"]
        extension = image.name.rsplit(".", 1)[-1].lower()
        file_name = f"community-posts/{uuid4()}.{extension}"

        storage = S3ActivityStorage()
        old_file_path = document.url_link

        try:
            new_file_path = storage.save(file_name, image)
        except Exception:
            logger.exception(
                "Failed to upload replacement community post image."
            )
            return error_response(
                message="Failed to upload image. Please try again.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            document.url_link = new_file_path
            document.save(
                update_fields=["url_link", "updated_at"],
            )
        except Exception:
            try:
                storage.delete(new_file_path)
            except Exception:
                logger.exception(
                    "Failed to clean up uploaded community post image: %s",
                    new_file_path,
                )
            raise

        if old_file_path and old_file_path != new_file_path:

            def delete_old_image():
                try:
                    storage.delete(old_file_path)
                except Exception:
                    logger.exception(
                        "Failed to delete old community post image: %s",
                        old_file_path,
                    )

            transaction.on_commit(delete_old_image)

        return success_response(
            message="Community post image updated successfully.",
            data={
                "imageId": document.id,
                "postId": document.activity_id,
                "imageUrl": get_activity_image_url(
                    document.url_link,
                ),
            },
            status=status.HTTP_200_OK,
        )


class LeaderboardAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        leaderboard = (
            Activity.objects
            .filter(
                deleted_at__isnull=True,
                end_time__isnull=False,
                user__isnull=False,
                user__is_active=True,
            )
            .values(
                "user_id",
                "user__first_name",
                "user__last_name",
                "user__profile_image_link",
            )
            .annotate(
                total_distance=Coalesce(
                    Sum("distance"),
                    Value(0.0),
                ),
            )
            .order_by("-total_distance", "user_id")
        )

        results = []

        for rank, item in enumerate(leaderboard, start=1):
            results.append({
                "rank": rank,
                "userId": item["user_id"],
                "firstName": item["user__first_name"],
                "lastName": item["user__last_name"],
                "profileImage": get_profile_image_url(
                    item["user__profile_image_link"]
                ),
                "totalDistance": float(item["total_distance"]),
            })

        return success_response(
            message="Leaderboard fetched successfully.",
            data=results,
            status=status.HTTP_200_OK,
        )


class TrendingAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        descriptions = Activity.objects.filter(
            deleted_at__isnull=True,
            visibility_type=VisibilityType.PUBLIC,
            mute_activity=False,
        ).values_list("description", flat=True).iterator(chunk_size=1000)
        hashtags = Counter()

        for description in descriptions:
            if description:
                tags = set(re.findall(r"#\w+", description.lower()))
                hashtags.update(tags)

        show_all = (
            request.query_params.get("all", "false").lower() == "true"
        )

        trending_tags = (
            hashtags.most_common()
            if show_all
            else hashtags.most_common(3)
        )

        data = [
            {
                "tag": tag,
                "count": count,
            }
            for tag, count in trending_tags
        ]

        return success_response(
            message="Trending hashtags fetched successfully.",
            data=data,
            status=status.HTTP_200_OK,
        )


class ActivityLikeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        activity = get_object_or_404(
            Activity,
            id=post_id,
            deleted_at__isnull=True,
        )

        created = ActivityLike.objects.get_or_create(
            friend=request.user,
            activity=activity,
        )

        # Notify only on a new like, and never notify yourself
        if created and activity.user_id and activity.user_id != request.user.id:
            payload = post_liked_notification(
                user_name=request.user.first_name,
                post_title=activity.title
            )
            try:
                send_notification_async(
                    event_type=NotificationType.POST_LIKED,
                    sender_id=request.user.id,
                    receiver_ids=[activity.user_id],
                    title=payload["title"],
                    message=payload["message"],
                    action_id=activity.id,
                    access_token=request.auth,
                )
            except Exception:
                logger.exception("Failed to send post liked notification")

        likes_count = ActivityLike.objects.filter(
            activity=activity
        ).count()

        return success_response(
            message="Activity liked successfully.",
            data={
                "activityId": activity.id,
                "likesCount": likes_count,
                "isLiked": True,
            },
            status=status.HTTP_200_OK
        )

    def delete(self, request, post_id):
        activity = get_object_or_404(Activity, id=post_id)

        ActivityLike.objects.filter(
            friend=request.user,
            activity=activity
        ).delete()

        likes_count = ActivityLike.objects.filter(
            activity=activity
        ).count()

        return success_response(
            message="Activity unliked successfully.",
            data={
                "activityId": activity.id,
                "likesCount": likes_count,
                "isLiked": False,
            },
            status=status.HTTP_200_OK
        )


class MyCommunityPostsView(generics.ListAPIView):
    serializer_class = CommunityPulseSerializer
    pagination_class = BasePagination
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        queryset = (
            Activity.objects
            .filter(
                user=user,
                deleted_at__isnull=True,
            )
            .select_related("user", "sports_category")
            .prefetch_related(
                "media",
                Prefetch(
                    "routes",
                    queryset=ActivityRoute.objects.order_by("sequence"),
                ),
            )
            .annotate(
                likes_count=Count("likes", distinct=True),
                comments_count=Count("comments", distinct=True),
                is_liked=Exists(
                    ActivityLike.objects.filter(
                        activity=OuterRef("pk"),
                        friend=user,
                    )
                ),
            )
            .order_by("-created_at", "-id")
        )

        return queryset


class CreateCommentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        with transaction.atomic():
            activity = get_object_or_404(
                Activity.objects.select_for_update(),
                id=post_id,
                deleted_at__isnull=True,
            )

            serializer = CreateCommentSerializer(
                data=request.data,
                context={
                    "request": request,
                    "activity": activity,
                },
            )

            serializer.is_valid(raise_exception=True)
            comment = serializer.save()

        user_id = request.user.id
        user_name = request.user.first_name
        parent = comment.parent_comment
        notified_ids = set()

        # Comment Reply Notification
        if parent and parent.friend_id and parent.friend_id != user_id:
            notified_ids.add(parent.friend_id)
            payload = comment_replied_notification(user_name=user_name)
            try:
                send_notification_async(
                    event_type=NotificationType.COMMENT_REPLIED,
                    sender_id=user_id,
                    receiver_ids=[parent.friend_id],
                    title=payload["title"],
                    message=payload["message"],
                    action_id=activity.id,
                    access_token=request.auth,
                )
            except Exception:
                logger.exception("Failed to send comment reply notification")

        # Comment on Post Notification
        if (
            activity.user_id
            and activity.user_id != user_id
            and activity.user_id not in notified_ids
        ):
            payload = post_commented_notification(user_name=user_name, post_title=activity.title)
            try:
                send_notification_async(
                    event_type=NotificationType.POST_COMMENTED,
                    sender_id=user_id,
                    receiver_ids=[activity.user_id],
                    title=payload["title"],
                    message=payload["message"],
                    action_id=activity.id,
                    access_token=request.auth,
                )
            except Exception:
                logger.exception("Failed to send post comment notification")

        return success_response(
            message="Comment added successfully.",
            status=status.HTTP_201_CREATED,
        )

    def get(self, request, post_id):
        activity = get_object_or_404(
            Activity,
            id=post_id,
            deleted_at__isnull=True,
        )

        comments = Comments.objects.filter(
            activity=activity,
            parent_comment__isnull=True,
            deleted_at__isnull=True,
        ).select_related(
            "friend"
        ).prefetch_related(
            Prefetch(
                "replies",
                queryset=Comments.objects.filter(
                    deleted_at__isnull=True,
                ).select_related(
                    "friend"
                ).order_by("created_at"),
            ),
            "replies__replies__friend",
            "replies__replies__replies__friend",
        )

        paginator = BasePagination()
        paginated_comments = paginator.paginate_queryset(
            comments,
            request,
        )

        serializer = CommentResponseSerializer(
            paginated_comments,
            many=True,
            context={"request": request},
        )

        return success_response(
            data=paginator.get_paginated_response(serializer.data).data,
            message="Comments fetched successfully.",
            status=status.HTTP_200_OK,
        )


class ActivityLikedByView(generics.ListAPIView):
    serializer_class = LikedBySerializer
    pagination_class = BasePagination
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        activity = get_object_or_404(
            Activity,
            id=self.kwargs["post_id"],
            deleted_at__isnull=True,
        )

        return (
            ActivityLike.objects.filter(
                activity=activity,
                friend__isnull=False,
            )
            .select_related("friend")
            .order_by("-created_at", "-id")
        )


class FollowUserView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        friend = get_object_or_404(
            Customer,
            id=user_id,
        )

        if request.user.id == friend.id:
            return error_response(
                message="You cannot follow yourself.",
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            follow, created = Follower.objects.get_or_create(
                user=request.user,
                friend=friend,
            )

            if not created:
                return success_response(
                    message="You are already following this user.",
                    status=status.HTTP_200_OK,
                )

            FollowerHistory.objects.create(
                user=request.user,
                friend=friend,
                action=ActionType.FOLLOW,
            )

        payload = user_followed_notification(
            user_name=request.user.first_name,
        )

        try:
            send_notification_async(
                event_type=NotificationType.USER_FOLLOWED,
                sender_id=request.user.id,
                receiver_ids=[friend.id],
                title=payload["title"],
                message=payload["message"],
                action_id=request.user.id,  # follower's profile
                access_token=request.auth,
            )

        except Exception:
            logger.exception("Failed to send follow notification")

        return success_response(
            message="User followed successfully.",
            status=status.HTTP_201_CREATED,
        )


class UnfollowUserView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, user_id):
        friend = get_object_or_404(
            Customer,
            id=user_id,
        )

        with transaction.atomic():
            follow = Follower.objects.select_for_update().filter(
                user=request.user,
                friend=friend,
            ).first()

            if not follow:
                return error_response(
                    message="You are not following this user.",
                    status=status.HTTP_400_BAD_REQUEST,
                )

            FollowerHistory.objects.create(
                user=request.user,
                friend=friend,
                action=ActionType.UNFOLLOW,
            )

            follow.delete()

        return success_response(
            message="User unfollowed successfully.",
            status=status.HTTP_200_OK,
        )


class FollowStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        profile_user = get_object_or_404(
            Customer,
            id=user_id,
        )

        is_following = Follower.objects.filter(
            user=request.user,
            friend=profile_user,
        ).exists()

        follows_you = Follower.objects.filter(
            user=profile_user,
            friend=request.user,
        ).exists()

        return success_response(
            data={
                "isFollowing": is_following,
                "followsYou": follows_you,
                "isFollowBack": follows_you and not is_following,
            },
            message="Follow status fetched successfully.",
            status=status.HTTP_200_OK,
        )


def soft_delete_comment(comment):
    now = timezone.now()

    comment_ids = [comment.id]
    parent_ids = [comment.id]

    while parent_ids:
        reply_ids = list(
            Comments.objects.filter(
                parent_comment_id__in=parent_ids,
                deleted_at__isnull=True,
            ).values_list("id", flat=True)
        )

        comment_ids.extend(reply_ids)
        parent_ids = reply_ids

    Comments.objects.filter(
        id__in=comment_ids,
        deleted_at__isnull=True,
    ).update(deleted_at=now)


class DeleteCommentView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, comment_id):
        with transaction.atomic():
            comment = get_object_or_404(
                Comments,
                id=comment_id,
                deleted_at__isnull=True,
            )

            get_object_or_404(
                Activity.objects.select_for_update(),
                id=comment.activity_id,
                deleted_at__isnull=True,
            )

            comment = get_object_or_404(
                Comments,
                id=comment_id,
                deleted_at__isnull=True,
            )

            is_comment_owner = comment.friend_id == request.user.id
            is_post_owner = comment.activity.user_id == request.user.id

            if not is_comment_owner and not is_post_owner:
                return error_response(
                    message="You are not allowed to delete this comment.",
                    status=status.HTTP_403_FORBIDDEN,
                )

            soft_delete_comment(comment)

        return success_response(
            message="Comment deleted successfully.",
            status=status.HTTP_200_OK,
        )


class FollowersListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        profile_user = get_object_or_404(
            Customer,
            id=user_id,
        )

        followers = Follower.objects.filter(
            friend=profile_user,
            user__isnull=False,
        ).select_related(
            "user"
        ).order_by("-created_at", "-id")

        followers_count = followers.count()

        paginator = BasePagination()
        paginated_followers = paginator.paginate_queryset(
            followers,
            request,
        )

        serializer = FollowersListSerializer(
            paginated_followers,
            many=True,
        )

        return success_response(
            data={
                "followersCount": followers_count,
                "followers": paginator.get_paginated_response(
                    serializer.data
                ).data,
            },
            message="Followers fetched successfully.",
            status=status.HTTP_200_OK,
        )


class FollowingListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        profile_user = get_object_or_404(
            Customer,
            id=user_id,
        )

        following = Follower.objects.filter(
            user=profile_user,
            friend__isnull=False,
        ).select_related(
            "friend"
        ).order_by("-created_at", "-id")

        following_count = following.count()

        paginator = BasePagination()
        paginated_following = paginator.paginate_queryset(
            following,
            request,
        )

        serializer = FollowingListSerializer(
            paginated_following,
            many=True,
        )

        return success_response(
            data={
                "followingCount": following_count,
                "following": paginator.get_paginated_response(
                    serializer.data
                ).data,
            },
            message="Following list fetched successfully.",
            status=status.HTTP_200_OK,
        )
