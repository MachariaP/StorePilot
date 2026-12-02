from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from userauths import views as userauths_views

urlpatterns = [
    path('user/password-change/', userauths_views.PasswordChangeView.as_view()),
    path('user/password-reset/', userauths_views.PasswordResetRequestView.as_view()),
    path('user/register/', userauths_views.RegisterView.as_view()),
    path('user/token/', userauths_views.MyTokenObtainPairView.as_view()),
    path('user/token/refresh/', TokenRefreshView.as_view()),
]
