
import logging
from concurrent.futures import ThreadPoolExecutor

from django.db import close_old_connections, transaction

logger = logging.getLogger(__name__)

notification_executor = ThreadPoolExecutor(
    max_workers=5,
    thread_name_prefix="notification",
)


def _submit_background_task(task, *args, **kwargs):
    try:
        notification_executor.submit(task, *args, **kwargs)
    except Exception:
        logger.exception("Failed to submit background task")


def run_async_after_commit(task, *args, **kwargs):
    """Run a callable in the background only after the DB transaction commits."""
    transaction.on_commit(
        lambda: _submit_background_task(task, *args, **kwargs)
    )


def _send_notification_task(**kwargs):
    on_success = kwargs.pop("on_success", None)

    from services.notification_service import send_notification_event

    close_old_connections()
    try:
        result = send_notification_event(**kwargs)

        if not result or not result.get("ok"):
            error = result.get("error") if result else "No result returned"
            logger.error(
                "Background notification publishing failed: %s",
                error,
            )
            return

        logger.info("Background notification published successfully")

        if on_success:
            try:
                on_success()
            except Exception:
                logger.exception(
                    "Notification succeeded, but its success callback failed"
                )

    except Exception:
        logger.exception(
            "Unexpected error in background notification task"
        )
    finally:
        close_old_connections()


def send_notification_async(**kwargs):
    """Schedule notification publishing after the active DB transaction commits."""
    transaction.on_commit(
        lambda: _submit_background_task(
            _send_notification_task,
            **kwargs,
        )
    )
