from django import forms
from django.contrib.auth.models import User
from catalogue.models import Item, Category


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            "title",
            "author",
            "category",
            "product_format",
            "price",
            "stock",
            "page_count",
            "description",
            "cover",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("The price must be more than 0.")
        return price

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "parent", "members_only"]
        labels = {
            "parent": "Parent category (leave empty for a top-level category)",
            "members_only": "ReadFast Plus members only",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only top-level categories can be parents, so the shop stays at two levels
        parents = Category.objects.filter(parent__isnull=True)
        # A category can't be its own parent
        if self.instance.id is not None:
            parents = parents.exclude(id=self.instance.id)
        self.fields["parent"].queryset = parents
        self.fields["parent"].required = False

    def clean_parent(self):
        parent = self.cleaned_data["parent"]
        if parent is not None:
            # A category that already has sub-categories can't become a sub-category itself
            if self.instance.id is not None:
                if self.instance.children.exists():
                    raise forms.ValidationError("This category has sub-categories, so it must stay top-level.")
        return parent

class UserAdminForm(forms.ModelForm):
    ROLE_CHOICES = [
        ("Users", "User"),
        ("ReadFast Plus", "ReadFast Plus member"),
        ("Administrators", "Administrator"),
    ]

    # Not a field on the User model: the role is the group the user belongs to
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "is_active"]
        labels = {
            "is_active": "Active (untick to block this account from logging in)",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-select the user's current role
        if self.instance.id is not None:
            if self.instance.groups.filter(name="Administrators").exists():
                self.fields["role"].initial = "Administrators"
            elif self.instance.groups.filter(name="ReadFast Plus").exists():
                self.fields["role"].initial = "ReadFast Plus"
            else:
                self.fields["role"].initial = "Users"

    def clean_email(self):
        email = self.cleaned_data["email"]
        other_users = User.objects.filter(email__iexact=email).exclude(id=self.instance.id)
        if email != "" and other_users.exists():
            raise forms.ValidationError("Another account already uses this email.")
        return email