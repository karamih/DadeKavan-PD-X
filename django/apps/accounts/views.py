from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import DetailView, UpdateView, CreateView

from .forms import UserProfileForm, UserRegistrationForm


class SignUpView(CreateView):
    form_class = UserRegistrationForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("accounts:login")


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    pass


class ProfileDetailView(LoginRequiredMixin, DetailView):
    template_name = "accounts/profile.html"

    def get_object(self, queryset=None):
        return self.request.user


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = UserProfileForm
    template_name = "accounts/profile_edit.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user
