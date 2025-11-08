from django.urls import path

from apps.users.views.device import DeviceRegisterCreateAPIView, DeviceListApiView
from apps.users.views.login import LoginAPIView
from apps.users.views.register import RegisterAPIView, VerifyCodeAPIView, ResendCodeAPIView

app_name = 'users'

urlpatterns = [
    path('devices/', DeviceRegisterCreateAPIView.as_view(), name='device-register'),
    path('devices/list/', DeviceListApiView.as_view(), name='device-list'),
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('register/verify/', VerifyCodeAPIView.as_view(), name='verify'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('resend/', ResendCodeAPIView.as_view(), name='resend'),
]