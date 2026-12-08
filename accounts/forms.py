from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from catalogue.models import Category


class RegisterForm(UserCreationForm):
    # extra fields on top of username and the two passwords from UserCreationForm
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=20, help_text="Digits only, e.g. 2101234567")
    address = forms.CharField(max_length=255)
    favourite_genre = forms.ModelChoiceField(
        queryset=Category.objects.filter(parent__isnull=False, members_only=False),
        required=False,
        empty_label="No favourite yet",
    )

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        # the same email can't register twice
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if phone.isdigit() == False:
            raise forms.ValidationError("The phone number must contain digits only.")
        if len(phone) < 10:
            raise forms.ValidationError("The phone number must be at least 10 digits.")
        return phone