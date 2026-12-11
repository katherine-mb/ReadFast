from django import forms

from catalogue.models import Item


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