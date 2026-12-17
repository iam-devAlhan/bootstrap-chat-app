from django.contrib.auth import login
from .forms import CleanSignUpForm
from django.shortcuts import redirect, render

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("/")

    if request.method == "POST":
        form = CleanSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/")
    else:
        form = CleanSignUpForm()

    return render(request, "accounts/signup.html", {"form": form})
