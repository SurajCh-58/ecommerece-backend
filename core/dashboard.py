"""
Ecommerce admin dashboard data.

Built from real data: orders, order items, payments, users, products and
categories. Revenue counts only actual sales: orders that are paid and not cancelled
(pending, failed and refunded orders are excluded).

When a widget has nothing to show yet (fresh database) it falls back to
deterministic demo data flagged with ``demo: True`` so the UI shows a small
"Demo" chip. Set ``DEMO_FALLBACK = False`` to show real (empty) values instead.
"""

import random
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.urls import NoReverseMatch, reverse
from django.utils import timezone

from order.models import Order, OrderItem
from product.models import Category, Product

CURRENCY = "Rs "
WINDOW_DAYS = 215          # enough history for the 6-month view
KPI_DAYS = 30              # KPI cards compare the last 30 days vs the 30 before
WEEKDAY_DAYS = 84          # "activity by weekday" looks at the last 12 weeks
LOW_STOCK_THRESHOLD = 5     # "low stock" means stock BELOW this number (0-4)
DEMO_FALLBACK = True       # show sample data for widgets with no real data yet
TABLE_ROWS = 8

# key, label, number format, accent colour, demo (base value per day)
METRICS = [
    ("revenue", "Revenue", "currency", "#fb923c", 1450),
    ("orders", "Orders", "number", "#22d3ee", 14),
    ("signups", "New Signups", "number", "#fb7185", 6),
    ("items_sold", "Items Sold", "number", "#34d399", 38),
]


def _valid_orders():
    """Orders that count towards sales (not cancelled, payment not failed/refunded)."""
    return Order.objects.exclude(order_status=Order.OrderStatus.CANCELLED).exclude(
        payment_status__in=[Order.PaymentStatus.FAILED, Order.PaymentStatus.REFUNDED]
    )


# --------------------------------------------------------------------------
# Daily maps: {date: value}. Real first, demo if there is no activity at all.
# --------------------------------------------------------------------------

def _as_map(rows, key):
    return {row[key]: float(row["v"] or 0) for row in rows if row[key]}


def _real_maps(since):
    User = get_user_model()
    orders = (
        _valid_orders()
        .filter(created_at__date__gte=since)
        .annotate(d=TruncDate("created_at"))
        .order_by()
        .values("d")
    )
    items = (
        OrderItem.objects.filter(
            order__in=_valid_orders().filter(created_at__date__gte=since)
        )
        .annotate(d=TruncDate("order__created_at"))
        .order_by()
        .values("d")
    )
    sales = (
        Order.objects.filter(
            payment_status=Order.PaymentStatus.PAID, created_at__date__gte=since
        )
        .exclude(order_status=Order.OrderStatus.CANCELLED)
        .annotate(d=TruncDate("created_at"))
        .order_by()
        .values("d")
    )
    return {
        # Revenue = actual sales only: paid, non-cancelled orders
        "revenue": _as_map(sales.annotate(v=Sum("total_amount")), "d"),
        "orders": _as_map(orders.annotate(v=Count("id")), "d"),
        "items_sold": _as_map(items.annotate(v=Sum("quantity")), "d"),
        "signups": _as_map(
            User.objects.filter(is_staff=False, date_joined__date__gte=since)
            .annotate(d=TruncDate("date_joined"))
            .order_by()
            .values("d")
            .annotate(v=Count("id")),
            "d",
        ),
    }


def _demo_map(key, base, today):
    rnd = random.Random(f"demo-{key}")      # same numbers on every page load
    out = {}
    for i in range(WINDOW_DAYS):
        day = today - timedelta(days=i)
        growth = 0.65 + 0.55 * (1 - i / WINDOW_DAYS)      # trends upward
        weekend = 1.2 if day.weekday() >= 5 else 1.0
        value = base * growth * weekend * rnd.uniform(0.7, 1.3)
        out[day] = round(value, 2) if key == "revenue" else float(round(value))
    return out


# --------------------------------------------------------------------------
# Series helpers
# --------------------------------------------------------------------------

def _days(end, count):
    return [end - timedelta(days=count - 1 - i) for i in range(count)]


def _daily_series(data, today, count, label):
    days = _days(today, count)
    return {
        "labels": [label(d) for d in days],
        "values": [round(data.get(d, 0), 2) for d in days],
    }


def _monthly_series(data, today, count=6):
    months, year, month = [], today.year, today.month
    for _ in range(count):
        months.append((year, month))
        month -= 1
        if month == 0:
            month, year = 12, year - 1
    months.reverse()
    totals = defaultdict(float)
    for day, value in data.items():
        totals[(day.year, day.month)] += value
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return {
        "labels": [names[m - 1] for _, m in months],
        "values": [round(totals[ym], 2) for ym in months],
    }


def _metric_payload(key, label, fmt, color, data, demo, today):
    days = _days(today, KPI_DAYS)
    previous = _days(today - timedelta(days=KPI_DAYS), KPI_DAYS)
    current_total = sum(data.get(d, 0) for d in days)
    previous_total = sum(data.get(d, 0) for d in previous)
    delta = (
        round((current_total - previous_total) / previous_total * 100, 1)
        if previous_total
        else None
    )
    return {
        "key": key,
        "label": label,
        "format": fmt,
        "color": color,
        "demo": demo,
        "value": round(current_total, 2),
        "delta": delta,
        "spark": [round(data.get(d, 0), 2) for d in days],
        "ranges": {
            "7d": _daily_series(data, today, 7, lambda d: d.strftime("%a")),
            "30d": _daily_series(data, today, 30, lambda d: f"{d:%b} {d.day}"),
            "6m": _monthly_series(data, today, 6),
        },
    }


def _weekday_totals(data, today):
    totals = [0.0] * 7                    # Monday .. Sunday
    for day in _days(today, WEEKDAY_DAYS):
        totals[day.weekday()] += data.get(day, 0)
    return [round(v, 2) for v in totals]


# --------------------------------------------------------------------------
# Donut: stock units by category
# --------------------------------------------------------------------------

def _categories_payload():
    rows = (
        Category.objects.annotate(units=Sum("products__stock"))
        .filter(units__gt=0)
        .order_by("-units")
        .values_list("name", "units")
    )
    rows = list(rows)
    demo = not rows and DEMO_FALLBACK
    if demo:
        rows = [("Electronics", 420), ("Fashion", 310), ("Home & Living", 240),
                ("Beauty", 160), ("Sports", 110), ("Toys", 60)]
    top, rest = rows[:5], rows[5:]
    labels = [name for name, _ in top]
    values = [int(units) for _, units in top]
    if rest:
        labels.append("Other")
        values.append(sum(int(units) for _, units in rest))
    return {"labels": labels, "values": values, "demo": demo}


# --------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------

def _user_url(user):
    try:
        return reverse("admin:custom_account_user_change", args=[user.pk])
    except NoReverseMatch:
        return None


def _registrations_table(today):
    User = get_user_model()
    users = list(
        User.objects.filter(is_staff=False).order_by("-date_joined")[:TABLE_ROWS]
    )
    if users or not DEMO_FALLBACK:
        rows = []
        for user in users:
            status = "active" if user.is_active else "inactive"
            rows.append({
                "name": user.full_name or user.get_username(),
                "email": user.email,
                "joined": timezone.localtime(user.date_joined).date().isoformat(),
                "status": status,
                "url": _user_url(user),
            })
        return {"demo": False, "rows": rows}

    demo = [
        ("Aarav Sharma", "aarav.sharma@example.com", 0, "active"),
        ("Maya Thompson", "maya.t@example.com", 1, "active"),
        ("Liam Carter", "liam.carter@example.com", 1, "active"),
        ("Sofia Rossi", "sofia.rossi@example.com", 2, "inactive"),
        ("Noah Williams", "noah.w@example.com", 3, "active"),
        ("Priya Patel", "priya.patel@example.com", 4, "active"),
        ("Ethan Brooks", "ethan.b@example.com", 6, "active"),
        ("Amelia Clark", "amelia.clark@example.com", 8, "active"),
    ]
    return {"demo": True, "rows": [
        {"name": n, "email": e, "joined": (today - timedelta(days=d)).isoformat(),
         "status": s, "url": None}
        for n, e, d, s in demo
    ]}


def _low_stock_table():
    if not Product.objects.exists() and DEMO_FALLBACK:
        demo = [
            ("Wireless Earbuds Pro", "Electronics", 2, 79.00),
            ("Classic Denim Jacket", "Fashion", 3, 64.50),
            ("Ceramic Pour-Over Set", "Home & Living", 4, 38.00),
            ("Vitamin C Serum", "Beauty", 5, 24.99),
            ("Yoga Mat Premium", "Sports", 6, 45.00),
            ("Smart Fitness Band", "Electronics", 7, 59.90),
            ("Linen Throw Pillow", "Home & Living", 8, 19.50),
            ("Trail Running Socks", "Sports", 9, 12.00),
        ]
        return {"demo": True, "rows": [
            {"name": n, "category": c, "stock": s, "price": p} for n, c, s, p in demo
        ]}
    products = (
        Product.objects.filter(is_active=True, stock__lt=LOW_STOCK_THRESHOLD)
        .select_related("category")
        .order_by("stock", "name")[:TABLE_ROWS]
    )
    return {"demo": False, "rows": [
        {"name": p.name, "category": p.category.name, "stock": p.stock,
         "price": float(p.price)}
        for p in products
    ]}


def _order_url(order):
    try:
        return reverse("admin:order_order_change", args=[order.pk])
    except NoReverseMatch:
        return None


def _orders_table():
    orders = list(
        Order.objects.select_related("user").order_by("-created_at")[:TABLE_ROWS]
    )
    if orders or not DEMO_FALLBACK:
        return {"demo": False, "rows": [
            {
                "id": o.pk,
                "customer": o.shipping_name or o.user.full_name or o.user.get_username(),
                "date": timezone.localtime(o.created_at).date().isoformat(),
                "status": o.order_status,
                "status_label": o.get_order_status_display(),
                "payment": o.payment_status,
                "amount": float(o.total_amount),
                "url": _order_url(o),
            }
            for o in orders
        ]}
    today = timezone.localdate()
    demo = [
        (1048, "Aarav Sharma", 0, "pending", "paid", 214.50),
        (1047, "Maya Thompson", 1, "shipped", "paid", 89.00),
        (1046, "Liam Carter", 1, "confirmed", "paid", 342.30),
        (1045, "Sofia Rossi", 2, "delivered", "paid", 57.99),
        (1044, "Noah Williams", 3, "cancelled", "failed", 120.00),
        (1043, "Priya Patel", 4, "delivered", "paid", 76.40),
        (1042, "Ethan Brooks", 6, "shipped", "paid", 268.10),
        (1041, "Amelia Clark", 8, "delivered", "paid", 45.00),
    ]
    return {"demo": True, "rows": [
        {"id": i, "customer": c, "date": (today - timedelta(days=d)).isoformat(),
         "status": st, "status_label": st.capitalize(), "payment": pay,
         "amount": a, "url": None}
        for i, c, d, st, pay, a in demo
    ]}


def _summary():
    User = get_user_model()
    customers = User.objects.filter(is_staff=False).count()
    products = Product.objects.count()
    low_stock = Product.objects.filter(
        is_active=True, stock__lt=LOW_STOCK_THRESHOLD
    ).count()
    if not customers and not products and DEMO_FALLBACK:
        return {"customers": 1248, "products": 86, "low_stock": 7, "demo": True}
    return {"customers": customers, "products": products,
            "low_stock": low_stock, "demo": False}


# --------------------------------------------------------------------------
# Unfold DASHBOARD_CALLBACK
# --------------------------------------------------------------------------

def dashboard_callback(request, context):
    today = timezone.localdate()
    since = today - timedelta(days=WINDOW_DAYS)
    real = _real_maps(since)

    metrics, weekday, any_demo = [], {}, False
    for key, label, fmt, color, demo_base in METRICS:
        data = real[key]
        demo = DEMO_FALLBACK and not any(data.values())
        if demo:
            data = _demo_map(key, demo_base, today)
        any_demo = any_demo or demo
        metrics.append(_metric_payload(key, label, fmt, color, data, demo, today))
        weekday[key] = _weekday_totals(data, today)

    categories = _categories_payload()
    tables = {
        "registrations": _registrations_table(today),
        "low_stock": _low_stock_table(),
        "orders": _orders_table(),
    }
    summary = _summary()
    any_demo = any_demo or categories["demo"] or summary["demo"] or any(
        t["demo"] for t in tables.values()
    )

    context["dashboard"] = {
        "currency": CURRENCY,
        "threshold": LOW_STOCK_THRESHOLD,
        "any_demo": any_demo,
        "metrics": metrics,
        "weekday": {
            "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "values": weekday,
        },
        "categories": categories,
        "tables": tables,
        "summary": summary,
    }
    return context
