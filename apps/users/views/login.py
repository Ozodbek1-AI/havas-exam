from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.users.models.user import User, PhoneVerification
from apps.users.serializers.user import LoginSerializer
from apps.users.utils.generate import generate_6_digit_code


class LoginAPIView(GenericAPIView):
    """
    Login with phone number and password
    If password is not set, send SMS code
    """
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data['phone_number']
        password = serializer.validated_data.get('password')

        # User topish
        user = User.objects.filter(phone_number=phone_number).first()

        if not user:
            return Response(
                {"error": "User with this phone number does not exist."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Agar user tasdiqlanmagan bo'lsa
        if not user.is_phone_verified:
            return Response(
                {
                    "error": "Phone number not verified.",
                    "message": "Please verify your phone number first."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        # Agar password berilgan bo'lsa
        if password:
            # Password bilan authentication
            if not user.check_password(password):
                return Response(
                    {"error": "Invalid password."},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # Muvaffaqiyatli login
            tokens = user.get_tokens()

            return Response(
                {
                    "message": "Login successful.",
                    "user": {
                        "id": user.id,
                        "phone_number": user.phone_number,
                        "username": user.username,
                        "email": user.email,
                        "full_name": user.full_name
                    },
                    "tokens": tokens
                },
                status=status.HTTP_200_OK
            )

        else:
            # Password yo'q - SMS code yuborish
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
            # send_sms(phone_number, f"Your login code: {code}")

            return Response(
                {
                    "message": "Verification code sent to your phone.",
                    "phone_number": phone_number,
                    "verification_id": verification.id,
                    "requires_verification": True,
                    # Development uchun - production da o'chirish kerak!
                    "code": code
                },
                status=status.HTTP_200_OK
            )