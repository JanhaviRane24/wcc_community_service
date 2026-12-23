from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


def get_s3_file_url(file_path, folder):
    if not file_path:
        return None

    return (
        f"{settings.AWS_S3_BASE_URL.rstrip('/')}/"
        f"{folder.strip('/')}/"
        f"{file_path.lstrip('/')}"
    )


def get_profile_image_url(file_path):
    return get_s3_file_url(file_path, "profile")


def get_center_image_url(file_path):
    return get_s3_file_url(file_path, "center")


def get_event_image_url(file_path):
    return get_s3_file_url(file_path, "event")


def get_activity_image_url(file_path):
    return get_s3_file_url(file_path, "activity")


class S3ProfileStorage(S3Boto3Storage):
    location = "profile"
    file_overwrite = True


class S3EventStorage(S3Boto3Storage):
    location = "event"
    file_overwrite = True


class S3ActivityStorage(S3Boto3Storage):
    location = "activity"
    file_overwrite = True


class S3CenterStorage(S3Boto3Storage):
    location = "center"
    file_overwrite = True
