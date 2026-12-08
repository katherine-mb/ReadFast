from django.contrib import admin

from .models import Category, Item, ItemView, Rating, SearchLog

admin.site.register(Category)
admin.site.register(Item)
admin.site.register(Rating)
admin.site.register(ItemView)
admin.site.register(SearchLog)