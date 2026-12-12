from django.urls import path

from . import views

app_name = "catalogue"

urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("shop/", views.shop, name="shop"),
    path("category/<int:category_id>/", views.category_detail, name="category_detail"),
    path("item/<int:item_id>/", views.item_detail, name="item_detail"),
    path("search/", views.search, name="search"),
    path("item/<int:item_id>/rate/", views.rate_item, name="rate_item"),
]