"""
Admin header notifications (the bell icon).

Built live from the database, nothing extra to migrate:
  * new orders            (last 7 days)
  * payments              (last 7 days)
  * new customer signups  (last 7 days)
  * low / out-of-stock products

Read state is kept per admin session (``notif_read`` = list of item keys), so
an item turns "read" once it is opened or "Mark all as read" is pressed. A
product's stock alert key contains its current stock, so it becomes unread
again if the stock level changes.
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import NoReverseMatch, reverse
from django.utils import timezone

from order.models import Order
from payment.models import Payment
from product.models import Product

CURRENCY = "Rs "
DAYS = 7              # how far back order / payment / signup items go
PER_SOURCE = 5        # max items per source
MAX_ITEMS = 12
LOW_STOCK_THRESHOLD = 5     # "low stock" means stock BELOW this number (0-4)
SESSION_KEY = "notif_read"


def _url(name, pk):
    try:
        return reverse(name, args=[pk])
    except NoReverseMatch:
        return None


def _money(value):
    return f"{CURRENCY}{value:,.2f}"


def build_notifications(request):
    since = timezone.now() - timedelta(days=DAYS)
    items = []

    # Orders
    for o in Order.objects.select_related("user").filter(created_at__gte=since)[:PER_SOURCE]:
        who = o.shipping_name or o.user.full_name or o.user.get_username()
        items.append({
            "key": f"order:{o.pk}",
            "icon": "receipt_long",
            "tone": "order",
            "title": f"New order #{o.pk} - {_money(o.total_amount)}",
            "text": f"{who} - {o.get_order_status_display()}",
            "time": o.created_at,
            "link": _url("admin:order_order_change", o.pk),
        })

    # Payments
    for p in (
        Payment.objects.select_related("user")
        .filter(created_at__gte=since)
        .order_by("-created_at")[:PER_SOURCE]
    ):
        items.append({
            "key": f"payment:{p.pk}:{p.payment_status}",
            "icon": "payments",
            "tone": "bad" if p.payment_status in ("failed", "canceled") else "pay",
            "title": f"Payment {p.get_payment_status_display().lower()} - {_money(p.amount)}",
            "text": f"{p.get_payment_method_display()} - order #{p.order_id}",
            "time": p.created_at,
            "link": _url("admin:payment_payment_change", p.pk),
        })

    # New customers
    User = get_user_model()
    for u in User.objects.filter(is_staff=False, date_joined__gte=since).order_by("-date_joined")[:PER_SOURCE]:
        items.append({
            "key": f"user:{u.pk}",
            "icon": "person_add",
            "tone": "user",
            "title": "New customer signed up",
            "text": u.full_name or u.get_username(),
            "time": u.date_joined,
            "link": _url("admin:custom_account_user_change", u.pk),
        })

    # Stock alerts (state based, no time)
    for pr in Product.objects.filter(is_active=True, stock__lt=LOW_STOCK_THRESHOLD).order_by("stock", "name")[:PER_SOURCE]:
        out = pr.stock == 0
        items.append({
            "key": f"stock:{pr.pk}:{pr.stock}",
            "icon": "inventory_2",
            "tone": "bad" if out else "warn",
            "title": f"{pr.name} is out of stock" if out else f"Low stock: {pr.name}",
            "text": "No units left" if out else f"Only {pr.stock} left",
            "time": None,
            "link": _url("admin:product_product_change", pr.pk),
        })

    now = timezone.now()
    items.sort(key=lambda i: i["time"] or now, reverse=True)
    items = items[:MAX_ITEMS]

    read = set(request.session.get(SESSION_KEY, []))
    for i in items:
        i["unread"] = i["key"] not in read
    return items


def mark_read(request, keys):
    """Add keys to the read list (and drop keys that no longer exist)."""
    live = {i["key"] for i in build_notifications(request)}
    read = set(request.session.get(SESSION_KEY, [])) & live
    read |= set(keys) & live
    request.session[SESSION_KEY] = sorted(read)
