from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponseRedirect
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from core.notifications import build_notifications, mark_read


def _back(request):
    nxt = request.POST.get("next") or request.GET.get("next") or ""
    if nxt and url_has_allowed_host_and_scheme(nxt, {request.get_host()}):
        return HttpResponseRedirect(nxt)
    return redirect(reverse("admin:index"))


@staff_member_required
def notification_open(request):
    """Mark one notification read, then go to its page."""
    key = request.GET.get("key")
    if key:
        mark_read(request, [key])
    return _back(request)


@staff_member_required
@require_POST
def notifications_read_all(request):
    mark_read(request, [i["key"] for i in build_notifications(request)])
    return _back(request)
