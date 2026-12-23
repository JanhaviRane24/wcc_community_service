from django.db import models
from utils.base_model import TimeStampedModel
from utils.choices import VisibilityType, ActionType, SubscriptionStatus, MediaType, CategoryType


class Country(TimeStampedModel):
    name = models.CharField(max_length=128)
    status = models.IntegerField(null=True, blank=True)
    position = models.IntegerField(null=True, blank=True)
    flag_url = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'country'
        verbose_name_plural = 'Country'

    def __str__(self):
        return self.name


class ActivityCategory(TimeStampedModel):
    title = models.CharField(max_length=512, unique=True)
    type = models.CharField(
        max_length=1,
        choices=CategoryType.choices,
        default=CategoryType.ACTIVITY,
    )

    class Meta:
        db_table = 'activity_category'
        verbose_name_plural = 'Activity Category'

    def __str__(self):
        return self.title


class SubscriptionPlan(TimeStampedModel):
    title = models.CharField(max_length=1024)
    status = models.CharField(
        max_length=2,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.ACTIVE
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'subscription_plan'
        verbose_name_plural = 'Subscription Plan'

    def __str__(self):
        return self.title


class Activity(TimeStampedModel):
    user = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )
    sports_category = models.ForeignKey(
        ActivityCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )
    title = models.CharField(max_length=1024, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    visibility_type = models.CharField(
        max_length=10,
        choices=VisibilityType.choices,
        default=VisibilityType.PUBLIC
    )
    allow_comments = models.BooleanField(default=True)
    distance = models.FloatField(null=True, blank=True)
    steps = models.IntegerField(null=True, blank=True)
    date = models.DateTimeField(null=True, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    pause_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    calories_burned = models.FloatField(null=True, blank=True)
    avg_speed = models.FloatField(null=True, blank=True)
    pace = models.FloatField(null=True, blank=True)
    mute_activity = models.BooleanField(default=False)
    hide_calories = models.BooleanField(default=False)
    hide_pace = models.BooleanField(default=False)
    hide_speed = models.BooleanField(default=False)
    hide_start_time = models.BooleanField(default=False)
    route_map = models.TextField(null=True, blank=True)
    pincode = models.ForeignKey(
        'authentication.Pincode',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )
    state = models.CharField(max_length=128, null=True, blank=True)
    country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )
    route = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'activity'
        verbose_name_plural = 'Activities'

    def __str__(self):
        return self.title or str(self.id)


class Follower(TimeStampedModel):
    user = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='following'
    )
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='followers'
    )

    class Meta:
        db_table = 'follower'
        unique_together = ('user', 'friend')
        verbose_name_plural = 'Follower'

    def __str__(self):
        return f"{self.user_id} follows {self.friend_id}"


class FollowerHistory(TimeStampedModel):
    user = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='follow_history'
    )
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='followed_history'
    )
    action = models.CharField(
        max_length=10,
        choices=ActionType.choices,
        default=ActionType.FOLLOW
    )

    class Meta:
        db_table = 'follower_history'
        verbose_name_plural = 'Follower History'

    def __str__(self):
        return f"{self.user_id} - {self.action}"


class Achievements(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='achievements'
    )
    title = models.CharField(max_length=1024, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image_url = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'achievements'
        verbose_name_plural = 'Achievements'

    def __str__(self):
        return self.title or str(self.id)


class ActivityMedia(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='media'
    )
    url_link = models.TextField(null=True, blank=True)
    type = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        choices=MediaType.choices
    )

    class Meta:
        db_table = 'activity_media'
        verbose_name_plural = 'Activity Media'

    def __str__(self):
        return f"Media - {self.activity}"


class ActivityLike(TimeStampedModel):
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_likes'
    )
    activity = models.ForeignKey(
        Activity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='likes'
    )

    class Meta:
        db_table = 'activity_like'
        unique_together = ('friend', 'activity')
        verbose_name_plural = 'Activity Like'

    def __str__(self):
        return f"Like - {self.activity}"


class Comments(TimeStampedModel):
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='comments'
    )
    activity = models.ForeignKey(
        Activity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='comments'
    )
    parent_comment = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies'
    )
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'comments'
        verbose_name_plural = 'Comments'

    def __str__(self):
        return f"Comment - {self.friend_id}"


class CommentLike(TimeStampedModel):
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='comment_likes'
    )
    comment = models.ForeignKey(
        Comments,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='likes'
    )

    class Meta:
        db_table = 'comment_like'
        unique_together = ('friend', 'comment')
        verbose_name_plural = 'Comment Like'

    def __str__(self):
        return f"CommentLike - {self.friend_id}"


class ActivityRoute(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='routes'
    )
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    sequence = models.IntegerField(null=True, blank=True)
    altitude = models.FloatField(null=True, blank=True)
    elevation_gain = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = 'activity_route'
        verbose_name_plural = 'Activity Route'

    def __str__(self):
        return f"Route - {self.activity}"


class SocialContent(TimeStampedModel):
    user = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='social_contents'
    )
    title = models.CharField(max_length=1024, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    allow_comments = models.BooleanField(default=True)
    video_link = models.TextField(null=True, blank=True)
    is_photo_uploaded = models.BooleanField(default=False)

    class Meta:
        db_table = 'social_content'
        verbose_name_plural = 'Social Content'

    def __str__(self):
        return f"Social Content - {self.id}"


class SocialContentMedia(TimeStampedModel):
    social_content = models.ForeignKey(
        SocialContent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='media'
    )
    url_link = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'social_content_media'
        verbose_name_plural = 'Social Content Media'

    def __str__(self):
        return f"Media - {self.social_content_id}"


class SocialContentLike(TimeStampedModel):
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='social_content_likes'
    )
    social_content = models.ForeignKey(
        SocialContent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='likes'
    )

    class Meta:
        db_table = 'social_content_like'
        unique_together = ('friend', 'social_content')
        verbose_name_plural = 'Social Content Like'

    def __str__(self):
        return f"Like - {self.social_content_id}"


class SocialContentComments(TimeStampedModel):
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='social_content_comments'
    )
    social_content = models.ForeignKey(
        SocialContent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='comments'
    )
    parent_comment = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies'
    )
    description = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'social_content_comments'
        verbose_name_plural = 'Social Content Comments'

    def __str__(self):
        return f"Comment - {self.friend_id}"


class SocialContentCommentLike(TimeStampedModel):
    friend = models.ForeignKey(
        'authentication.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='social_content_comment_likes'
    )
    comment = models.ForeignKey(
        SocialContentComments,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='likes'
    )

    class Meta:
        db_table = 'social_content_comment_like'
        unique_together = ('friend', 'comment')
        verbose_name_plural = 'Social Content Comment Like'

    def __str__(self):
        return f"CommentLike - {self.friend_id}"
