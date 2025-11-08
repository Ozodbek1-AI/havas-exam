# apps/users/serializers.py
import random

from django.core.validators import RegexValidator
from rest_framework import serializers

from apps.users.models.user import User, PhoneVerification



class RegisterSerializer(serializers.Serializer):
    """
    Serializer for user registration
    """
    phone_number = serializers.CharField(
        max_length=17,
        validators=[
            RegexValidator(
                regex=r'^\+?998[0-9]{9}$',
                message="Phone number must be in format: +998XXXXXXXXX"
            )
        ]
    )

    def validate_phone_number(self, value):
        """
        Telefon raqamini formatlash
        """
        if not value.startswith('+'):
            value = '+' + value
        return value


class VerifyCodeSerializer(serializers.Serializer):
    """
    Serializer for SMS code verification
    """
    phone_number = serializers.CharField(max_length=17)
    code = serializers.CharField(
        min_length=6,
        max_length=6,
        validators=[
            RegexValidator(
                regex=r'^\d{6}$',
                message="Code must be 6 digits"
            )
        ]
    )

class LoginSerializer(serializers.Serializer):
    """
    Flexible login serializer - accepts email, username, or phone_number
    """
    identifier = serializers.CharField(
        required=True,
        help_text="Email, username, or phone number"
    )
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        identifier = attrs.get('identifier')
        password = attrs.get('password')

        if not identifier or not password:
            raise serializers.ValidationError('Both identifier and password are required.')

        # Try to find user by email, username, or phone_number
        user = None
        try:
            # Try email first
            if '@' in identifier:
                user = User.objects.get(email=identifier)
            # Try phone number
            elif identifier.replace('+', '').replace('-', '').replace(' ', '').isdigit():
                user = User.objects.get(phone_number=identifier)
            # Try username
            else:
                user = User.objects.get(username=identifier)
        except User.DoesNotExist:
            raise serializers.ValidationError('Invalid credentials.')

        # Check password
        if user and not user.check_password(password):
            raise serializers.ValidationError('Invalid credentials.')

        # Check if user is active
        if user and not user.is_active:
            raise serializers.ValidationError('User account is disabled.')

        attrs['user'] = user
        return attrs


class UserResponseSerializer(serializers.ModelSerializer):
    """Serializer for user data in response"""

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'phone_number',
            'first_name', 'last_name', 'middle_name',
            'full_name', 'is_staff', 'is_superuser',
            'is_email_verified', 'is_phone_verified',
            'date_of_birth', 'created_at'
        ]
        read_only_fields = fields


class ResendCodeSerializer(serializers.Serializer):
    """
    Serializer for resending verification code
    """
    phone_number = serializers.CharField(max_length=17)


class SetPasswordSerializer(serializers.Serializer):
    """
    Serializer for setting/updating password
    """
    old_password = serializers.CharField(write_only=True, required=False)
    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[
            RegexValidator(
                regex=r'^(?=.*[A-Za-z])(?=.*\d)',
                message="Password must contain at least one letter and one number"
            )
        ]
    )
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match"
            })
        return attrs




class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id','phone_number','email',
            'username','first_name','last_name',
            'middle_name','full_name','date_of_birth',
            'is_phone_verified','is_email_verified',
            'is_active','created_at','updated_at'
        ]
        read_only_fields = [
            'id','phone_number','is_phone_verified',
            'is_email_verified','is_active','created_at','updated_at'
        ]

    def get_full_name(self, obj):
        if obj.first_name and obj.last_name:
            return f"{obj.first_name} {obj.last_name}".strip()
        return obj.username or obj.phone_number or f"User #{obj.id}"