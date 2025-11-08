from django.urls import path

from apps.users.views.device import DeviceRegisterCreateAPIView, DeviceListApiView
from apps.users.views.login import LoginAPIView
from apps.users.views.register import RegisterAPIView, VerifyCodeAPIView, ResendCodeAPIView
from apps.users.views.user_profile import UserProfileAPIView
from apps.users.views.version import AppVersionCreateApiView, AppVersionUpdateApiView, AppVersionDetailApiView

app_name = 'users'

urlpatterns = [
    path('devices/', DeviceRegisterCreateAPIView.as_view(), name='device-register'),
    path('devices/list/', DeviceListApiView.as_view(), name='device-list'),
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('register/verify/', VerifyCodeAPIView.as_view(), name='verify'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('resend/', ResendCodeAPIView.as_view(), name='resend'),
    path('profile/', UserProfileAPIView.as_view(), name='profile'),

    path('version/', AppVersionCreateApiView.as_view(), name='version'),
    path('version-list/', AppVersionDetailApiView.as_view(), name='version-list'),
    path('version-update/<int:pk>/', AppVersionUpdateApiView.as_view(), name='version-update'),
]