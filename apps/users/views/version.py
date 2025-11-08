from rest_framework import status
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.models.device import AppVersion
from apps.users.serializers.version import AppVersionCreateSerializer, AppVersionSerializer, AppVersionUpdateSerializer


class AppVersionCreateApiView(CreateAPIView):
    permission_classes = [AllowAny]
    queryset = AppVersion.objects.all()
    serializer_class = AppVersionCreateSerializer


class AppVersionDetailApiView(APIView):
    permission_classes = []
    def get(self,request):
        try:
            version = AppVersion.objects.all()
        except AppVersion.DoesNotExist:
            return Response({"message": "App version not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AppVersionSerializer(version,many=True)
        return Response(serializer.data)

class AppVersionUpdateApiView(APIView):
    permission_classes = [AllowAny]
    def put(self,request,pk):
        try:
            version = AppVersion.objects.get(pk=pk)
        except AppVersion.DoesNotExist:
            return Response({"message": "App version not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AppVersionUpdateSerializer(instance=version, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message":"App Version updated","version":serializer.data},
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

    def delete(self,request,pk):
        try:
            version = AppVersion.objects.get(pk=pk)
            version.delete()
            return Response({"message":"App Version successfully deleted"},status=status.HTTP_200_OK)
        except AppVersion.DoesNotExist:
            return Response({"errors":"App Version not found"},status=404)


