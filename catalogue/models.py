from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    # A category with a parent is a sub-category; top-level categories have no parent
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    # True for Early releases: only ReadFast Plus members and admins can see it
    members_only = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        if self.parent is None:
            return self.name
        else:
            return f"{self.parent.name} > {self.name}"


class Item(models.Model):
    FORMAT_CHOICES = [
        ("paperback", "Paperback"),
        ("hardcover", "Hardcover"),
        ("ebook", "E-book"),
        ("audiobook", "Audiobook"),
        ("accessory", "Accessory"),
    ]

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    product_format = models.CharField(max_length=20, choices=FORMAT_CHOICES)
    # Only books have pages, so accessories leave this empty
    page_count = models.PositiveIntegerField(null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    cover = models.ImageField(upload_to="covers/", blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="items")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.author != "":
            return f"{self.title} by {self.author}"
        else:
            return self.title


class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ratings")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="ratings")
    stars = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    rated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Each user can rate each item only once (a second rating updates the first)
        constraints = [
            models.UniqueConstraint(fields=["user", "item"], name="one_rating_per_user_per_item"),
        ]

    def __str__(self):
        return f"{self.user.username} rated {self.item.title}: {self.stars}/5"


class ItemView(models.Model):
    # Visitors who aren't logged in are saved with no user
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="item_views"
    )
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="views")
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item.title} viewed at {self.viewed_at}"


class SearchLog(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="searches"
    )
    term = models.CharField(max_length=200)
    searched_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'"{self.term}" at {self.searched_at}'