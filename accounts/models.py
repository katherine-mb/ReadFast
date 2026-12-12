from django.contrib.auth.models import User
from django.db import models
import math
from datetime import date, timedelta
from catalogue.models import Category, Item


class Profile(models.Model):
    # Extra registration details; Django's User already holds username, email and names
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)
    favourite_genre = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="fans"
    )

    def __str__(self):
        return f"Profile of {self.user.username}"


class ReadingProgress(models.Model):
    # My Library: one row per book a user owns
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reading_progress")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="readers")
    pages_read = models.PositiveIntegerField(default=0)
    pages_per_day = models.PositiveIntegerField(default=20)
    started_on = models.DateField(auto_now_add=True)
    finished = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "item"], name="one_progress_per_user_per_book"),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.item.title} ({self.pages_read} pages read)"

    def pages_left(self):
        if self.item.page_count is None:
            return 0
        remaining = self.item.page_count - self.pages_read
        if remaining < 0:
            return 0
        else:
            return remaining

    def percent_complete(self):
        if self.item.page_count is None or self.item.page_count == 0:
            return 0
        percent = int(self.pages_read * 100 / self.item.page_count)
        if percent > 100:
            return 100
        else:
            return percent

    def estimated_finish_date(self):
        # theres no estimate once the book is finished or without a reading pace
        if self.finished == True:
            return None
        if self.pages_per_day <= 0:
            return None
        # rouond up to the next day if theres a fraction of a day left
        days_needed = math.ceil(self.pages_left() / self.pages_per_day)
        return date.today() + timedelta(days=days_needed)