from django.urls import path

from . import views

app_name = "management"

urlpatterns = [
    path("", views.item_list, name="item_list"),
    path("products/add/", views.item_create, name="item_create"),
    path("products/<int:item_id>/edit/", views.item_edit, name="item_edit"),
    path("products/<int:item_id>/delete/", views.item_delete, name="item_delete"),
]