from django.urls import path
from django.contrib.auth.views import LogoutView

from .views import UserLoginView, profile_view


urlpatterns = [
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', profile_view, name='profile'),
]