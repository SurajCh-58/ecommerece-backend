from core.notifications import build_notifications


def admin_notifications(request):
    """Feeds the header bell (templates/unfold/helpers/userlinks.html)."""
    user = getattr(request, "user", None)
    path = request.path
    if not (user and user.is_authenticated and user.is_staff) or not path.startswith("/admin/"):
        return {}
    items = build_notifications(request)
    return {
        "notifications": items,
        "notifications_unread": sum(1 for i in items if i["unread"]),
    }
