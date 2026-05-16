from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import AccessibilitySettings
from rest_framework import serializers

class AccessibilitySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessibilitySettings
        fields = ['textToSpeech', 'captionsEnabled', 'largeText', 'highContrast', 'reduceMotion']

class AccessibilitySettingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        settings, created = AccessibilitySettings.objects.get_or_create(user=user)
        serializer = AccessibilitySettingsSerializer(settings)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        settings, created = AccessibilitySettings.objects.get_or_create(user=user)
        serializer = AccessibilitySettingsSerializer(settings, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Accessibility settings updated", "data": serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
