from django.urls import path

from . import views

app_name = "management"

urlpatterns = [
    path("", views.item_list, name="item_list"),
    path("products/add/", views.item_create, name="item_create"),
    path("products/<int:item_id>/edit/", views.item_edit, name="item_edit"),
    path("products/<int:item_id>/delete/", views.item_delete, name="item_delete"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_create, name="category_create"),
    path("categories/<int:category_id>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:category_id>/delete/", views.category_delete, name="category_delete"),
    path("users/", views.user_list, name="user_list"),
    path("users/<int:user_id>/edit/", views.user_edit, name="user_edit"),
    path("users/<int:user_id>/delete/", views.user_delete, name="user_delete"),
]