from django.db import models
from django.utils.translation import gettext_lazy as _


class UserType(models.TextChoices):
    CUSTOMER = 'customer', _('Customer')


class Status(models.IntegerChoices):
    ACTIVE = 1, _('Active')
    INACTIVE = 0, _('Inactive')


class VerificationStatus(models.TextChoices):
    IN_PROGRESS = 'IP', 'In-Progress'
    APPROVED = 'AP', 'Approved'
    REJECTED = 'RJ', 'Rejected'


class MaritalStatus(models.TextChoices):
    MARRIED = 'M', _('Married')
    SINGLE = 'S', _('Single')


class Gender(models.TextChoices):
    MALE = 'M', _('Male')
    FEMALE = 'F', _('Female')
    OTHER = 'O', _('Other')


class EventType(models.TextChoices):
    ONLINE = 'O', _('Online')
    OFFLINE = 'F', _('Offline')


class DocumentType(models.TextChoices):
    BANNER = 'B', _('Banner')
    LEGAL_DOC = 'L', _('Legal Document')
    QR_CODE = 'Q', _('QR Code')


class OrderStatus(models.TextChoices):
    UPCOMING = 'UC', 'Up-Coming'
    COMPLETED = 'CM', 'Completed'
    ONGOING = 'OG', 'On-Going'
    CANCELLED = 'CN', 'Cancelled'
    NOT_COMPLETED = 'NC', 'Not Completed'


class OnlineLinkStatus(models.TextChoices):
    ACTIVE = 'A', 'Active'
    INACTIVE = 'IA', 'In-Active'
    EXPIRED = 'EX', 'Expired'


class BannerType(models.TextChoices):
    PRIMARY_BANNER = 'primary_banner', 'Primary-Banner'
    SECONDARY_BANNER = 'secondary_banner', 'Secondary-Banner'


class MediaFileUpload(models.TextChoices):
    PROFILE = 'profile', _('Profile Picture')
    DOCUMENT = 'document', _('Document')
    EVENT_BANNERS = 'event-banners', _('Event Banners')
    EVENT_PERMISSION = 'event-permission-letter', _('Event Permission Letter')


class BloodGroup(models.TextChoices):
    A_POS = 'A+', 'A+'
    A_NEG = 'A-', 'A-'
    B_POS = 'B+', 'B+'
    B_NEG = 'B-', 'B-'
    O_POS = 'O+', 'O+'
    O_NEG = 'O-', 'O-'
    AB_POS = 'AB+', 'AB+'
    AB_NEG = 'AB-', 'AB-'


class RoleType(models.TextChoices):
    SUPER_ADMIN = 'super-admin', _('Super Admin')
    ADMIN = 'admin', _('Admin')
    MANAGER = 'manager', _('Manager')
    MEMBER = 'member', _('Member')
    CUSTOMER = 'customer', _('Customer')


class VisibilityType(models.TextChoices):
    PUBLIC = 'public', _('Public')
    PRIVATE = 'private', _('Private')
    FRIENDS = 'friends', _('Friends')


class ActionType(models.TextChoices):
    FOLLOW = 'follow', _('Follow')
    UNFOLLOW = 'unfollow', _('Unfollow')


class SubscriptionStatus(models.TextChoices):
    ACTIVE = 'A', _('Active')
    INACTIVE = 'IA', _('In-Active')
    CANCELLED = 'AC', _('Cancelled')


class MediaType(models.TextChoices):
    IMAGE = 'image', 'Image'
    VIDEO = 'video', 'Video'


class NutritionFromChoices(models.TextChoices):
    CENTER = 'C', _('Center')
    HOME = 'H', _('Home')
    BOTH = 'B', _('Both')


class TakenAtChoices(models.TextChoices):
    CENTER = 'C', _('Center')
    HOME = 'H', _('Home')


class SlotChoices(models.TextChoices):
    MORNING = "M", _("Morning")
    AFTERNOON = "A", _("Afternoon")
    EVENING = "E", _("Evening")


class StatusChoices(models.TextChoices):
    ACTIVE = "A", _('Active')
    COMPLETED = "C", _('Completed')


class RequestStatus(models.TextChoices):
    PENDING = 'pending', _('Pending')
    ACCEPTED = 'accepted', _('Accepted')
    REJECTED = 'rejected', _('Rejected')


class CategoryType(models.TextChoices):
    ACTIVITY = "A", "Activity"
    SOCIAL_CONTENT = "S", "Social Content"
