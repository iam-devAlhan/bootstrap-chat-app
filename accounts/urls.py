from django.urls import path
from accounts import views
from django.contrib.auth import views as auth_views
from .forms import CleanAuthenticationForm

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(
        template_name="accounts/login.html",
        authentication_form=CleanAuthenticationForm,
        redirect_authenticated_user=True
    ),
    name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout")
]