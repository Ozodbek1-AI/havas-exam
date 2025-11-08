from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from apps.users.models.user import User
from apps.users.serializers.user import UserSerializer


class UserProfileAPIView(APIView):
    """
    Get user profile
    - Admin: barcha userlarni ko'radi
    - Oddiy user: faqat o'z profilini ko'radi
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        # Admin bo'lsa - barcha userlar
        if user.is_staff or user.is_superuser:
            users = User.objects.filter(is_deleted=False).order_by('-created_at')
            serializer = UserSerializer(users, many=True)
            return Response(
                {
                    "total": users.count(),
                    "users": serializer.data
                },
                status=status.HTTP_200_OK
            )

        # Oddiy user - faqat o'z profili
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)