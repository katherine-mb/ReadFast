from datetime import date, timedelta

from django.db.models import Avg, Count, DecimalField, F, Q, Sum
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from catalogue.models import Category, Rating, SearchLog
from management.decorators import admin_required
from orders.models import OrderItem


def read_filters(request):
    # the default
    # the last 30 days on all categories
    end_date = timezone.localdate()
    start_date = end_date - timedelta(days=29)

    start_text = request.GET.get("start", "")
    end_text = request.GET.get("end", "")
    category_text = request.GET.get("category", "")

    if start_text != "":
        try:
            start_date = date.fromisoformat(start_text)
        except ValueError:
            # not a real date so just use the default
            start_date = end_date - timedelta(days=29)

    if end_text != "":
        try:
            end_date = date.fromisoformat(end_text)
        except ValueError:
            end_date = timezone.localdate()

    #if the dates are the wrong way round, swap them
    if start_date > end_date:
        temporary = start_date
        start_date = end_date
        end_date = temporary

    category = None
    if category_text.isdigit():
        category = Category.objects.filter(id=int(category_text)).first()

    return start_date, end_date, category


def revenue_sum():
    # price paid x quantity added up in the database
    return Sum(F("price_at_purchase") * F("quantity"), output_field=DecimalField(max_digits=10, decimal_places=2))


@admin_required
def dashboard(request):
    start_date, end_date, category = read_filters(request)
    top_categories = Category.objects.filter(parent=None).prefetch_related("children").order_by("name")

    return render(request, "analytics/dashboard.html", {
        "top_categories": top_categories,
        "start_date": start_date,
        "end_date": end_date,
    })


@admin_required
def dashboard_data(request):
    start_date, end_date, category = read_filters(request)

    # every product line sold between the two dates
    lines = OrderItem.objects.filter(
        order__created_at__date__gte=start_date,
        order__created_at__date__lte=end_date,
    )
    ratings = Rating.objects.filter(
        rated_at__date__gte=start_date,
        rated_at__date__lte=end_date,
    )
    searches = SearchLog.objects.filter(
        searched_at__date__gte=start_date,
        searched_at__date__lte=end_date,
    )

    #a top-level category includes all of its sub-categories
    if category is not None:
        in_category = Q(item__category=category) | Q(item__category__parent=category)
        lines = lines.filter(in_category)
        ratings = ratings.filter(in_category)

    # headline numbers
    totals = lines.aggregate(
        revenue=revenue_sum(),
        orders=Count("order", distinct=True),
        units=Sum("quantity"),
    )
    rating_totals = ratings.aggregate(average=Avg("stars"))

    revenue = 0
    if totals["revenue"] is not None:
        revenue = float(totals["revenue"])

    units = 0
    if totals["units"] is not None:
        units = totals["units"]

    average_rating = 0
    if rating_totals["average"] is not None:
        average_rating = round(float(rating_totals["average"]), 1)

    # revenue per day (days with no sales get 0)
    daily = lines.annotate(day=TruncDate("order__created_at")).values("day").annotate(revenue=revenue_sum()).order_by("day")
    revenue_by_day = {}
    for row in daily:
        revenue_by_day[row["day"]] = float(row["revenue"])

    day_labels = []
    day_values = []
    current = start_date
    while current <= end_date:
        day_labels.append(current.strftime("%d %b"))
        if current in revenue_by_day:
            day_values.append(revenue_by_day[current])
        else:
            day_values.append(0)
        current = current + timedelta(days=1)

    # top 5 best sellers by units sold
    best_sellers = lines.values("title_at_purchase").annotate(units=Sum("quantity")).order_by("-units", "title_at_purchase")[:5]
    best_labels = []
    best_values = []
    for row in best_sellers:
        best_labels.append(row["title_at_purchase"])
        best_values.append(row["units"])

    # revenue by category
    by_category = lines.values("item__category__name").annotate(revenue=revenue_sum()).order_by("-revenue")
    category_labels = []
    category_values = []
    for row in by_category:
        if row["item__category__name"] is None:
            category_labels.append("Deleted products")
        else:
            category_labels.append(row["item__category__name"])
        category_values.append(float(row["revenue"]))

    # top 5 rated items
    top_rated = []
    for row in ratings.values("item__title").annotate(average=Avg("stars"), count=Count("id")).order_by("-average", "-count")[:5]:
        top_rated.append({
            "title": row["item__title"],
            "average": round(float(row["average"]), 1),
            "count": row["count"],
        })

    # top 5 search terms (searches have no category so only the dates apply)
    top_searches = []
    for row in searches.values("term").annotate(times=Count("id")).order_by("-times", "term")[:5]:
        top_searches.append({"term": row["term"], "times": row["times"]})

    return JsonResponse({
        "totals": {
            "revenue": revenue,
            "orders": totals["orders"],
            "units": units,
            "average_rating": average_rating,
        },
        "daily": {"labels": day_labels, "values": day_values},
        "best_sellers": {"labels": best_labels, "values": best_values},
        "categories": {"labels": category_labels, "values": category_values},
        "top_rated": top_rated,
        "top_searches": top_searches,
    })