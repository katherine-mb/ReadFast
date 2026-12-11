from django import forms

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