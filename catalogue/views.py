from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactForm


def index(request):
    return render(request, "catalogue/index.html")


def about(request):
    return render(request, "catalogue/about.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            # Turn the stored value (e.g. "bug") into its label (e.g. "Bug")
            subject_label = ""
            for value, label in ContactForm.SUBJECT_CHOICES:
                if value == form.cleaned_data["subject"]:
                    subject_label = label

            # Keep what was sent in the session so the confirmation modal can show it after the redirect
            request.session["contact_sent"] = {
                "name": form.cleaned_data["name"],
                "email": form.cleaned_data["email"],
                "subject": subject_label,
                "message": form.cleaned_data["message"],
            }
            # Redirect so refreshing the page doesn't submit the form again
            return redirect("catalogue:contact")
    else:
        form = ContactForm()

    # After a successful submission, take the details out of the session (so the modal shows only once)
    sent = None
    if "contact_sent" in request.session:
        sent = request.session.pop("contact_sent")

    return render(request, "catalogue/contact.html", {"form": form, "sent": sent})