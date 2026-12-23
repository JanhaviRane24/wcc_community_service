from rest_framework import serializers
from utils.camel_case_to_snake_case_converter import CamelCaseModelSerializer
from .models import (
    Activity,
    ActivityMedia,
    ActivityRoute,
    ActivityCategory,
    Comments,
    ActivityLike,
    Follower,
)
from django.db import transaction
from django.utils import timezone
from utils.constants import DATE_FORMAT
from utils.storages import get_profile_image_url, get_s3_file_url


class CreatePostSerializer(CamelCaseModelSerializer):
    caption = serializers.CharField(
        source="description",
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    class Meta:
        model = Activity
        fields = [
            "id",
            "title",
            "caption",
            "allow_comments",
        ]
        read_only_fields = ["id"]

    @transaction.atomic
    def create(self, validated_data):
        activity = Activity.objects.create(
            user=self.context["request"].user,
            **validated_data,
        )

        return activity

    def to_representation(self, instance):
        return CreatePostResponseSerializer(
            instance,
            context=self.context,
        ).data


class PostMediaSerializer(CamelCaseModelSerializer):
    url = serializers.CharField(source="url_link")

    class Meta:
        model = ActivityMedia
        fields = ["id", "type", "url"]


class CreatePostResponseSerializer(CamelCaseModelSerializer):
    user = serializers.SerializerMethodField()
    caption = serializers.CharField(source="description")
    allow_comments = serializers.BooleanField()
    media = PostMediaSerializer(many=True, read_only=True)
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()

    class Meta:
        model = Activity
        fields = [
            "id",
            "user",
            "title",
            "caption",
            "allow_comments",
            "media",
            "likes_count",
            "comments_count",
            "created_at",
        ]

    def get_user(self, obj):
        return {
            "id": obj.user.id,
            "first_name": obj.user.first_name,
            "last_name": obj.user.last_name,
            "profile_image": get_profile_image_url(
                obj.user.profile_image_link
            ),
        }

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_comments_count(self, obj):
        return obj.comments.count()

    def get_created_at(self, obj):
        if not obj.created_at:
            return None

        local_value = timezone.localtime(obj.created_at)

        return {
            "date": local_value.strftime(DATE_FORMAT),
            "time": local_value.strftime("%I:%M %p").lstrip("0"),
        }


class CommunityPulseMediaSerializer(CamelCaseModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ActivityMedia
        fields = [
            "id",
            "type",
            "image_url",
        ]

    def get_image_url(self, obj):
        if not obj.url_link:
            return None

        return get_s3_file_url(
            obj.url_link,
            "activity",
        )


class CommunityPulseRouteSerializer(CamelCaseModelSerializer):
    class Meta:
        model = ActivityRoute
        fields = [
            "latitude",
            "longitude",
            "sequence",
            "altitude",
            "elevation_gain",
        ]


class CommunityPulseSerializer(CamelCaseModelSerializer):
    user = serializers.SerializerMethodField()

    caption = serializers.CharField(
        source="description",
        read_only=True
    )

    media = CommunityPulseMediaSerializer(
        many=True,
        read_only=True
    )

    route = CommunityPulseRouteSerializer(
        source="routes",
        many=True,
        read_only=True
    )

    likes_count = serializers.IntegerField(read_only=True)
    comments_count = serializers.IntegerField(read_only=True)
    is_liked = serializers.BooleanField(read_only=True)

    calories_burned = serializers.SerializerMethodField()
    avg_speed = serializers.SerializerMethodField()
    start_time = serializers.SerializerMethodField()
    end_time = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    pace = serializers.SerializerMethodField()

    class Meta:
        model = Activity
        fields = [
            "id",
            "user",
            "title",
            "caption",
            "distance",
            "steps",
            "date",
            "start_time",
            "end_time",
            "calories_burned",
            "avg_speed",
            "pace",
            "media",
            "route",
            "likes_count",
            "comments_count",
            "is_liked",
            "created_at",
            "mute_activity",
            "hide_calories",
            "hide_pace",
            "hide_speed",
            "hide_start_time",

        ]

    def get_user(self, obj):
        if not obj.user:
            return None

        return {
            "id": obj.user.id,
            "first_name": obj.user.first_name,
            "last_name": obj.user.last_name,
            "profileImage": get_profile_image_url(
                obj.user.profile_image_link
            ),
        }

    def get_calories_burned(self, obj):
        if obj.hide_calories:
            return None

        return obj.calories_burned

    def get_avg_speed(self, obj):
        if not obj.sports_category:
            return None

        category = obj.sports_category.title.strip().lower()

        if category in {"Cycling", "cycle"}:
            if obj.hide_speed:
                return None
            return obj.avg_speed

        return None

    def get_start_time(self, obj):
        if obj.hide_start_time or not obj.start_time:
            return None

        return obj.start_time.strftime("%I:%M %p").lstrip("0")

    def get_end_time(self, obj):
        if not obj.end_time:
            return None

        return obj.end_time.strftime("%I:%M %p").lstrip("0")

    def get_created_at(self, obj):
        if not obj.created_at:
            return None

        return obj.created_at.strftime("%d-%m-%Y %I:%M %p").lstrip("0")

    def get_pace(self, obj):
        if not obj.sports_category:
            return None

        category = obj.sports_category.title.strip().lower()

        if category in {"Run", "Running", "Walk", "Walking"}:
            if obj.hide_pace:
                return None
            return obj.pace

        return None


class UpdatePostSerializer(CamelCaseModelSerializer):
    caption = serializers.CharField(
        source="description",
        required=False,
        allow_null=False,
        allow_blank=True,
    )

    class Meta:
        model = Activity
        fields = [
            "title",
            "caption",
            "allow_comments",
        ]

    @transaction.atomic
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance

    def to_representation(self, instance):
        return CreatePostResponseSerializer(
            instance,
            context=self.context,
        ).data


class SaveLiveActivitySerializer(CamelCaseModelSerializer):
    caption = serializers.CharField(
        source="description",
        required=False,
        allow_null=False,
        allow_blank=True,
    )

    route_map = serializers.CharField(
        required=False,
        allow_null=True,
        allow_blank=True,
    )

    sports_category = serializers.PrimaryKeyRelatedField(
        queryset=ActivityCategory.objects.all(),
        required=True,
    )

    class Meta:
        model = Activity
        fields = [
            "title",
            "caption",
            "visibility_type",
            "allow_comments",
            "sports_category",
            "mute_activity",
            "hide_calories",
            "hide_pace",
            "hide_speed",
            "hide_start_time",
            "distance",
            "route_map",

        ]

    def validate(self, attrs):
        sports_category = attrs.get("sports_category")

        if not sports_category:
            raise serializers.ValidationError({
                "sports_category": "Activity category is required."
            })

        category = sports_category.title.strip().lower()

        run_or_walk = category in {
            "run", "running", "walk", "walking"
        }

        cycling = category in {
            "cycling", "cycle"
        }

        hide_pace = attrs.get("hide_pace", False)
        hide_speed = attrs.get("hide_speed", False)

        if run_or_walk and hide_speed:
            raise serializers.ValidationError({
                "hide_speed": "Speed cannot be hidden for Run or Walk."
            })

        if cycling and hide_pace:
            raise serializers.ValidationError({
                "hide_pace": "Pace cannot be hidden for Cycling."
            })

        if not run_or_walk and not cycling:
            if hide_pace or hide_speed:
                raise serializers.ValidationError({
                    "hide_pace": (
                        "Pace and speed hiding are supported only for "
                        "Run, Walk, and Cycling."
                    ),
                    "hide_speed": (
                        "Pace and speed hiding are supported only for "
                        "Run, Walk, and Cycling."
                    ),
                })

        return attrs


class CommunityPostImageUploadSerializer(serializers.Serializer):
    activity_id = serializers.PrimaryKeyRelatedField(
        queryset=Activity.objects.none(),
        source="activity",
        required=True,
    )
    image = serializers.ImageField(
        required=True,
        allow_null=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get("request")

        if request and request.user.is_authenticated:
            self.fields["activity_id"].queryset = (
                Activity.objects.filter(
                    user=request.user,
                    deleted_at__isnull=True,
                )
            )


class CommunityPostImageUpdateSerializer(serializers.Serializer):
    image = serializers.ImageField(
        required=True,
        allow_null=False,
    )


class CreateCommentSerializer(CamelCaseModelSerializer):
    description = serializers.CharField(
        required=True,
        allow_null=False,
        allow_blank=False,
    )

    parent_comment = serializers.PrimaryKeyRelatedField(
        queryset=Comments.objects.filter(
            deleted_at__isnull=True,
        ),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Comments
        fields = [
            "id",
            "description",
            "parent_comment",
        ]
        read_only_fields = ["id"]

    def validate_description(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError(
                "Comment cannot be empty."
            )
        return value

    def validate(self, attrs):
        activity = self.context["activity"]
        parent_comment = attrs.get("parent_comment")

        if not activity.allow_comments:
            raise serializers.ValidationError({
                "message": "Comments are disabled for this activity."
            })

        if parent_comment and parent_comment.activity_id != activity.id:
            raise serializers.ValidationError({
                "parent_comment": (
                    "Parent comment must belong to the same activity."
                )
            })

        return attrs

    def create(self, validated_data):
        return Comments.objects.create(
            friend=self.context["request"].user,
            activity=self.context["activity"],
            **validated_data,
        )


class CommentResponseSerializer(CamelCaseModelSerializer):
    user = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comments
        fields = [
            "id",
            "description",
            "user",
            "parent_comment",
            "replies",
            "created_at",
        ]

    def get_user(self, obj):
        if not obj.friend:
            return None

        return {
            "id": obj.friend.id,
            "first_name": obj.friend.first_name,
            "last_name": obj.friend.last_name,
            "profile_image": get_profile_image_url(
                obj.friend.profile_image_link
            ),
        }

    def get_replies(self, obj):
        replies = obj.replies.all()

        return CommentResponseSerializer(
            replies,
            many=True,
            context=self.context,
        ).data


class LikedBySerializer(CamelCaseModelSerializer):
    user = serializers.SerializerMethodField()

    class Meta:
        model = ActivityLike
        fields = ["id", "user", "created_at"]

    def get_user(self, obj):
        if not obj.friend:
            return None

        return {
            "id": obj.friend.id,
            "first_name": obj.friend.first_name,
            "last_name": obj.friend.last_name,
            "profile_image": get_profile_image_url(
                obj.friend.profile_image_link
            ),
        }


class FollowersListSerializer(CamelCaseModelSerializer):
    user = serializers.SerializerMethodField()

    class Meta:
        model = Follower
        fields = ["id", "user", "created_at"]

    def get_user(self, obj):
        if not obj.user:
            return None

        return {
            "id": obj.user.id,
            "first_name": obj.user.first_name,
            "last_name": obj.user.last_name,
            "profile_image": get_profile_image_url(
                obj.user.profile_image_link
            ),
        }


class FollowingListSerializer(CamelCaseModelSerializer):
    friend = serializers.SerializerMethodField()

    class Meta:
        model = Follower
        fields = ["id", "friend", "created_at"]

    def get_friend(self, obj):
        if not obj.friend:
            return None

        return {
            "id": obj.friend.id,
            "first_name": obj.friend.first_name,
            "last_name": obj.friend.last_name,
            "profile_image": get_profile_image_url(
                obj.friend.profile_image_link
            ),
        }
