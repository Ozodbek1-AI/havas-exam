from django.utils import timezone
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from apps.users.models.user import PhoneVerification, User
from apps.users.serializers.user import (
    RegisterSerializer,
    VerifyCodeSerializer,
    ResendCodeSerializer
)
from apps.users.utils.generate import generate_username, generate_6_digit_code, generate_password


class RegisterAPIView(GenericAPIView):
    """
    User registration with phone number
    Sends SMS verification code
    """
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data['phone_number']

        # Check if user already exists
        user = User.objects.filter(phone_number=phone_number).first()

        if user:
            # Agar user mavjud bo'lsa va telefon tasdiqlangan bo'lsa
            if user.is_phone_verified and user.is_active:
                return Response(
                    {
                        "error": "User with this phone number already exists and is verified.",
                        "message": "Please use login endpoint."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Agar user mavjud lekin tasdiqlanmagan bo'lsa
            # Eski kodlarni bekor qilish
            PhoneVerification.objects.filter(
                user=user,
                used=False
            ).update(used=True)
        else:
            # Yangi user yaratish - create_user method avtomatik save qiladi
            user = User.objects.create_user(
                phone_number=phone_number,
                username=generate_username(),
                password=generate_password(),
                is_active=False,
                is_phone_verified=False
            )

        # Yangi verification code yaratish
        code = generate_6_digit_code()
        verification = PhoneVerification.objects.create(
            user=user,
            code=code
        )

        # TODO: SMS service integration
        # send_sms(phone_number, f"Your verification code: {code}")

        return Response(
            {
                "message": "Verification code sent to your phone.",
                "phone_number": phone_number,
                "code": code  # Development uchun - production da o'chirish kerak!
            },
            status=status.HTTP_201_CREATED
        )


class VerifyCodeAPIView(GenericAPIView):
    """
    Verify SMS code and activate user
    """
    permission_classes = [AllowAny]
    serializer_class = VerifyCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data['phone_number']
        code = serializer.validated_data['code']

        # User topish
        user = User.objects.filter(phone_number=phone_number).first()

        if not user:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Verification code tekshirish
        verification = PhoneVerification.objects.filter(
            user=user,
            code=code,
            used=False
        ).order_by('-created_at').first()

        if not verification:
            return Response(
                {"error": "Invalid verification code."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not verification.is_valid():
            return Response(
                {"error": "Verification code has expired. Please request a new one."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # User ni aktivlashtirish
        user.is_active = True
        user.is_phone_verified = True
        user.save(update_fields=['is_active', 'is_phone_verified'])

        # Verification kodni ishlatilgan deb belgilash
        verification.used = True
        verification.save(update_fields=['used'])

        # Token yaratish
        tokens = user.get_tokens()

        return Response(
            {
                "message": "Phone number verified successfully.",
                "user": {
                    "id": user.id,
                    "phone_number": user.phone_number,
                    "username": user.username,
                    "is_active": user.is_active,
                    "is_phone_verified": user.is_phone_verified
                },
                "tokens": tokens
            },
            status=status.HTTP_200_OK
        )


class ResendCodeAPIView(GenericAPIView):
    """
    Resend verification code to user's phone
    """
    permission_classes = [AllowAny]
    serializer_class = ResendCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data['phone_number']

        # User topish
        user = User.objects.filter(phone_number=phone_number).first()

        if not user:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Oxirgi yuborilgan kodni tekshirish (rate limiting)
        last_verification = PhoneVerification.objects.filter(
            user=user
        ).order_by('-created_at').first()

        if last_verification:
            time_since_last = timezone.now() - last_verification.created_at
            if time_since_last.total_seconds() < 60:  # 1 daqiqa kutish
                wait_time = 60 - int(time_since_last.total_seconds())
                return Response(
                    {
                        "error": f"Please wait {wait_time} seconds before requesting a new code."
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS
                )

        # Eski kodlarni bekor qilish
        PhoneVerification.objects.filter(
            user=user,
            used=False
        ).update(used=True)

        # Yangi kod yaratish
        code = generate_6_digit_code()
        verification = PhoneVerification.objects.create(
            user=user,
            code=code
        )

        # TODO: SMS service integration
        # send_sms(phone_number, f"Your verification code: {code}")

        return Response(
            {
                "message": "New verification code sent to your phone.",
                "phone_number": phone_number,
                "code": code  # Development uchun - production da o'chirish kerak!
            },
            status=status.HTTP_200_OK
        )