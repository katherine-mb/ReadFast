from django.urls import path

from . import views

app_name = "management"

urlpatterns = [
    path("", views.item_list, name="item_list"),
    path("products/add/", views.item_create, name="item_create"),
]