from django import forms


class ContactForm(forms.Form):
    SUBJECT_CHOICES = [
        ("bug", "Bug"),
        ("feedback", "Feedback"),
        ("help", "Help"),
        ("other", "Other..."),
    ]

    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    subject = forms.ChoiceField(choices=SUBJECT_CHOICES, initial="feedback")
    message = forms.CharField(max_length=2000, widget=forms.Textarea)