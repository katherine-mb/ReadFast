from django.shortcuts import render

# Create your views here.
def index(request):
    return render(request, "catalogue/index.html")


def about(request):
    return render(request, "catalogue/about.html")


def contact(request):
    return render(request, "catalogue/contact.html")