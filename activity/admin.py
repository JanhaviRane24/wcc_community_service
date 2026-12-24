# from django.contrib import admin
# from django.utils.html import format_html
# from unfold.admin import ModelAdmin
# from urllib.parse import parse_qsl

# from .models import (
#     Country,
#     ActivityCategory,
#     SubscriptionPlan,
#     Activity,
#     Follower,
#     FollowerHistory,
#     Achievements,
#     ActivityMedia,
#     ActivityLike,
#     Comments,
#     CommentLike,
#     ActivityRoute,
# )


# # ---------------------------------------------------------------------------
# # Shared mixins / filters
# # ---------------------------------------------------------------------------

# class SoftDeleteListFilter(admin.SimpleListFilter):
#     """Filter records by soft-delete status (deleted_at)."""
#     title = "deleted status"
#     parameter_name = "deleted_status"

#     def lookups(self, request, model_admin):
#         return (
#             ("active", "Active (not deleted)"),
#             ("deleted", "Deleted"),
#         )

#     def queryset(self, request, queryset):
#         if self.value() == "active":
#             return queryset.filter(deleted_at__isnull=True)
#         if self.value() == "deleted":
#             return queryset.filter(deleted_at__isnull=False)
#         return queryset


# class TimestampReadOnlyMixin:
#     """created_at / updated_at / deleted_at are always readonly in admin."""

#     list_max_show_all = 10
#     base_readonly = ("created_at", "updated_at", "deleted_at")

#     def _deleted_filter_used(self, request):
#         params = dict(request.GET.items())
#         params.update(dict(parse_qsl(params.get("_changelist_filters", ""))))
#         return params.get("deleted_status") == "deleted"

#     def get_queryset(self, request):
#         qs = super().get_queryset(request)
#         if not self._deleted_filter_used(request):
#             qs = qs.filter(deleted_at__isnull=True)
#         return qs

#     def get_list_display(self, request):
#         columns = list(super().get_list_display(request))
#         if self._deleted_filter_used(request) and "deleted_at" not in columns:
#             columns.append("deleted_at")
#         return columns

#     def get_readonly_fields(self, request, obj=None):
#         readonly = list(super().get_readonly_fields(request, obj))

#         for field in self.base_readonly:
#             if field not in readonly:
#                 readonly.append(field)

#         return readonly

#     @admin.display(
#         boolean=True,
#         description="Deleted?"
#     )
#     def is_deleted(self, obj):
#         return obj.deleted_at is not None


# class ActivityMediaInline(admin.TabularInline):
#     model = ActivityMedia
#     extra = 0
#     fields = ("type", "url_link", "created_at")
#     readonly_fields = ("created_at",)
#     show_change_link = True


# class ActivityRouteInline(admin.TabularInline):
#     model = ActivityRoute
#     extra = 0
#     fields = ("sequence", "latitude", "longitude", "altitude", "elevation_gain")
#     ordering = ("sequence",)
#     show_change_link = True


# class ActivityLikeInline(admin.TabularInline):
#     model = ActivityLike
#     extra = 0
#     fields = ("friend", "created_at")
#     readonly_fields = ("created_at",)
#     raw_id_fields = ("friend",)
#     show_change_link = True


# class CommentsInline(admin.TabularInline):
#     model = Comments
#     fk_name = "activity"
#     extra = 0
#     fields = ("friend", "parent_comment", "description", "created_at")
#     readonly_fields = ("created_at",)
#     raw_id_fields = ("friend",)
#     autocomplete_fields = ("parent_comment",)
#     show_change_link = True


# class CommentLikeInline(admin.TabularInline):
#     model = CommentLike
#     extra = 0
#     fields = ("friend", "created_at")
#     readonly_fields = ("created_at",)
#     raw_id_fields = ("friend",)
#     show_change_link = True


# class AchievementsInline(admin.TabularInline):
#     model = Achievements
#     extra = 0
#     fields = ("title", "description", "image_url")
#     show_change_link = True


# @admin.register(Country)
# class CountryAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "name", "status", "position", "flag_preview", "created_at", "is_deleted")
#     list_filter = ("status", SoftDeleteListFilter)
#     search_fields = ("name",)
#     ordering = ("position", "name")
#     list_per_page = 10

#     @admin.display(description="Flag")
#     def flag_preview(self, obj):
#         if obj.flag_url:
#             return format_html('<img src="{}" style="max-height:20px;" />', obj.flag_url)
#         return "-"


# @admin.register(ActivityCategory)
# class ActivityCategoryAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "title", "created_at", "updated_at", "is_deleted")
#     search_fields = ("title",)
#     list_filter = (SoftDeleteListFilter,)
#     ordering = ("title",)
#     list_per_page = 10


# @admin.register(SubscriptionPlan)
# class SubscriptionPlanAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = (
#         "id", "title", "status", "start_date", "end_date",
#         "created_at", "updated_at", "is_deleted",
#     )
#     list_filter = ("status", SoftDeleteListFilter)
#     search_fields = ("title",)
#     date_hierarchy = "start_date"
#     ordering = ("-start_date",)
#     list_per_page = 10


# @admin.register(Activity)
# class ActivityAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = (
#         "id",
#         "title",
#         "user",
#         "sports_category",
#         "visibility_type",
#         "distance",
#         "steps",
#         "calories_burned",
#         "avg_speed",
#         "date",
#         "start_time",
#         "end_time",
#         "pause_time",
#         "country",
#         "state",
#         "pincode",
#         "is_deleted",
#     )
#     list_display_links = ("id", "title")
#     list_filter = ("visibility_type", "sports_category", "country", SoftDeleteListFilter)
#     search_fields = ("title", "state", "user__id")
#     raw_id_fields = ("user", "pincode")
#     autocomplete_fields = ("sports_category", "country")
#     date_hierarchy = "date"
#     ordering = ("-date", "-created_at")
#     list_per_page = 10
#     fieldsets = (
#         ("Basic Info", {
#             "fields": ("user", "sports_category", "title", "description", "visibility_type")
#         }),
#         ("Metrics", {
#             "fields": ("distance", "steps", "calories_burned", "avg_speed")
#         }),
#         ("Timing", {
#             "fields": ("date", "start_time", "end_time")
#         }),
#         ("Location", {
#             "fields": ("pincode", "state", "country", "route")
#         }),
#         ("Timestamps", {
#             "fields": ("created_at", "updated_at", "deleted_at"),
#             "classes": ("collapse",),
#         }),
#     )
#     inlines = [ActivityMediaInline, ActivityRouteInline,
#                ActivityLikeInline, CommentsInline, AchievementsInline]

#     def get_queryset(self, request):
#         qs = super().get_queryset(request)
#         return qs.select_related("user", "sports_category", "country", "pincode")


# @admin.register(Follower)
# class FollowerAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "user", "friend", "created_at", "is_deleted")
#     list_filter = (SoftDeleteListFilter,)
#     search_fields = ("user__id", "friend__id")
#     raw_id_fields = ("user", "friend")
#     ordering = ("-created_at",)
#     list_per_page = 10


# @admin.register(FollowerHistory)
# class FollowerHistoryAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "user", "friend", "action", "created_at", "is_deleted")
#     list_filter = ("action", SoftDeleteListFilter)
#     search_fields = ("user__id", "friend__id")
#     raw_id_fields = ("user", "friend")
#     ordering = ("-created_at",)
#     list_per_page = 10


# @admin.register(Achievements)
# class AchievementsAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "title", "activity", "image_preview", "created_at", "is_deleted")
#     list_filter = (SoftDeleteListFilter,)
#     search_fields = ("title", "description", "activity__id", "activity__title")
#     autocomplete_fields = ("activity",)
#     ordering = ("-created_at",)
#     list_per_page = 10

#     @admin.display(description="Image")
#     def image_preview(self, obj):
#         if obj.image_url:
#             return format_html(
#                 '<img src="{}" style="max-height:50px;max-width:80px;" />', obj.image_url
#             )
#         return "-"


# @admin.register(ActivityMedia)
# class ActivityMediaAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "activity", "type", "media_preview", "created_at", "is_deleted")
#     list_filter = ("type", SoftDeleteListFilter)
#     search_fields = ("activity__id", "activity__title", "url_link")
#     autocomplete_fields = ("activity",)
#     ordering = ("-created_at",)
#     list_per_page = 10

#     @admin.display(description="Preview")
#     def media_preview(self, obj):
#         if not obj.url_link:
#             return "-"
#         if obj.type == "image":
#             return format_html(
#                 '<img src="{}" style="max-height:60px;max-width:100px;" />', obj.url_link
#             )
#         return format_html('<a href="{}" target="_blank">Open</a>', obj.url_link)


# @admin.register(ActivityLike)
# class ActivityLikeAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "activity", "friend", "created_at", "is_deleted")
#     list_filter = (SoftDeleteListFilter,)
#     search_fields = ("activity__id", "activity__title", "friend__id")
#     autocomplete_fields = ("activity",)
#     raw_id_fields = ("friend",)
#     ordering = ("-created_at",)
#     list_per_page = 10


# @admin.register(Comments)
# class CommentsAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = (
#         "id", "activity", "friend", "short_description",
#         "parent_comment", "created_at", "is_deleted",
#     )
#     list_filter = (SoftDeleteListFilter,)
#     search_fields = ("description", "activity__id", "friend__id")
#     autocomplete_fields = ("activity", "parent_comment")
#     raw_id_fields = ("friend",)
#     ordering = ("-created_at",)
#     inlines = [CommentLikeInline]
#     list_per_page = 10

#     @admin.display(description="Description")
#     def short_description(self, obj):
#         if not obj.description:
#             return "-"
#         return (obj.description[:60] + "…") if len(obj.description) > 60 else obj.description


# @admin.register(CommentLike)
# class CommentLikeAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = ("id", "comment", "friend", "created_at", "is_deleted")
#     list_filter = (SoftDeleteListFilter,)
#     search_fields = ("comment__id", "friend__id")
#     autocomplete_fields = ("comment",)
#     raw_id_fields = ("friend",)
#     ordering = ("-created_at",)
#     list_per_page = 10


# @admin.register(ActivityRoute)
# class ActivityRouteAdmin(TimestampReadOnlyMixin, ModelAdmin):
#     list_display = (
#         "id", "activity", "sequence", "latitude", "longitude",
#         "altitude", "elevation_gain", "created_at",
#     )
#     list_filter = (SoftDeleteListFilter,)
#     search_fields = ("activity__id", "activity__title")
#     autocomplete_fields = ("activity",)
#     ordering = ("activity", "sequence")
#     list_per_page = 10
