from django.urls import path
from django.contrib.auth.views import LogoutView

from .views import UserLoginView, profile_view, index


urlpatterns = [
    path('', index, name='index-page'),
    path('accounts/login/', UserLoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('accounts/profile/', profile_view, name='profile'),
]