from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from expenses import views as expense_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/signup/", expense_views.signup, name="signup"),
    path("", include("expenses.urls")),
]
