from django.utils import timezone


def center_request_notification(request_obj):
    return {
        "title": (
            f"New member request for "
            f"{request_obj.center.name}"
        ),
        "message": (
            f"{request_obj.from_user.first_name} "
            f"wants to join your center and selected "
            f"{request_obj.nutrition_from} "
            f"for nutrition."
        )
    }


def membership_approved_notification(center_name):
    return {
        "title": (
            f"You're now a member of "
            f"{center_name}!"
        ),
        "message": (
            "Your membership request has been approved. "
            "Your center can now help you track nutrition "
            "and wellness activity."
        )
    }


def membership_rejected_notification(
    center_name
):
    return {
        "title": (
            f"Update on your request "
            f"to join {center_name}"
        ),
        "message": (
            "Your membership request was not approved "
            "at this time. You can explore another "
            "center or contact the center for help."
        )
    }


def center_manager_assigned_notification(
    center_name
):
    return {
        "title": (
            f"You've been assigned to "
            f"{center_name}"
        ),
        "message": (
            f"You are now a manager for "
            f"{center_name}. "
            "You can review member requests, "
            "manage nutrition kits, and record "
            "nutrition from your center dashboard."
        )
    }


def center_deleted_notification(
    center_name,
):
    return {
        "title": (
            f"{center_name} "
            f"is no longer available in WellnessCenterClub"
        ),
        "message": (
            "This center has been removed from WellnessCenterClub. "
            "Please contact WellnessCenterClub support if you need help "
            "with your membership or wellness records."
        )
    }


def nutrition_kit_updated_notification(
    center_name,
    kits_added,
    available_balance,
):
    return {
        "title": (
            "Your nutrition kit has been updated"
        ),
        "message": (
            f"{kits_added} nutrition kit(s) "
            f"were added at {center_name}. "
            f"Your available shake balance "
            f"is now {available_balance}."
        )
    }


def nutrition_recorded_notification(
    center_name,
    shakes_recorded,
    remaining_balance,
    marking_date,
):
    today = timezone.localdate()

    if marking_date == today:
        title = "Nutrition recorded for today 🍹"
    else:
        title = (
            f"Nutrition recorded for "
            f"{marking_date.strftime('%d %b %Y')}"
        )

    return {
        "title": title,
        "message": (
            f"{shakes_recorded} shake have been recorded "
            f"for you at {center_name}. "
        ),
    }


def nutrition_kit_finished_notification(
    center_name,
):
    return {
        "title": "Your nutrition kit is finished",
        "message": (
            f"Your shake balance at {center_name} "
            f"is now zero. Contact your center "
            f"to renew your nutrition kit."
        ),
    }


def bmi_report_ready_notification():
    return {
        "title": "Your BMI report is ready 📊",
        "message": (
            "Your latest wellness assessment has been saved. "
            "View your report to see your measurements and "
            "personalised reference values."
        ),
    }


def bmi_guest_report_saved_notification(
    guest_first_name,
):
    return {
        "title": "Guest BMI report saved ",
        "message": (
            f"The BMI report for "
            f"{guest_first_name} "
            f"has been saved successfully."
        ),
    }


def event_submitted_notification(
    event_name,
):
    return {
        "title": "New Event Approval Request",
        "message": (
            f"A new event \"{event_name}\" has been submitted "
            "by a manager and is awaiting your review and approval."
        ),
    }


def event_published_notification(
    event_name,
):
    return {
        "title": (
            "Your event is live! "
        ),
        "message": (
            f"\"{event_name}\" has been approved "
            "and is now available in WellnessCenterClub."
        ),
    }


def event_needs_changes_notification(
    event_name,
    review_comment,
):
    return {
        "title": (
            "Your event needs an update "
        ),
        "message": (
            f"\"{event_name}\" was not approved yet. "
            f"Reviewer note: {review_comment}"
        ),
    }


def event_reminder_notification(
    event_name,
    time_text,
):
    return {
        "title": (
            f"Your event is coming up: {event_name} 🗓️"
        ),
        "message": (
            f"Your event starts {time_text}. "
            "Take a moment to make sure "
            "everything is ready."
        ),
    }


def nutrition_low_balance_notification(
    center_name,
    remaining_balance,
):
    return {
        "title": "Your nutrition kit is running low 📢",
        "message": (
            f"Your shake balance at {center_name} "
            f"is running low. Only {remaining_balance} "
            "shake(s) remaining. Contact your center "
            "to replenish your nutrition kit."
        ),
    }


def post_liked_notification(user_name, post_title):
    return {
        "title": f"{user_name} liked your {post_title} post. ❤️",
        "message": "Keep sharing your amazing moments!",
    }


def post_commented_notification(user_name, post_title):
    return {
        "title": f"{user_name} commented on your {post_title} post. 💬",
        "message": f"See what {user_name} said about your {post_title} post.",
    }


def comment_replied_notification(user_name):
    return {
        "title": f"{user_name} replied to your comment. 💬",
        "message": "They replied to your comment. Tap to join the conversation.",
    }


def user_followed_notification(user_name):
    return {
        "title": f"{user_name} started following you. ✅",
        "message": "Check out their profile and connect with them.",
    }
