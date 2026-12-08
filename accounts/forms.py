from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from catalogue.models import Category
from .models import Profile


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

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        # another account can't already use this email (the user's own account is excluded)
        other_users = User.objects.filter(email__iexact=email).exclude(id=self.instance.id)
        if other_users.exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "address", "favourite_genre"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # only offer genres (sub-categories), never Early releases
        self.fields["favourite_genre"].queryset = Category.objects.filter(
            parent__isnull=False, members_only=False
        )
        self.fields["favourite_genre"].required = False

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if phone.isdigit() == False:
            raise forms.ValidationError("The phone number must contain digits only.")
        if len(phone) < 10:
            raise forms.ValidationError("The phone number must be at least 10 digits.")
        return phone