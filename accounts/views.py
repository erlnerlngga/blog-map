from django.contrib.auth import login
from django.shortcuts import redirect, render

from accounts.forms import RegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("/map/")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/map/")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})
