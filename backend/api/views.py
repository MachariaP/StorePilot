from django.conf import settings
from django.core.mail import EmailMessage
from rest_framework import generics, serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle


class ContactSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    message = serializers.CharField(max_length=3000)


class ContactAPIView(generics.GenericAPIView):
    """Email the site owner. The visitor's address is only used for the reply."""

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = ContactSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'contact'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not settings.CONTACT_EMAIL:
            return Response({'detail': 'The contact form is not set up yet.'}, status=503)
        data = serializer.validated_data
        EmailMessage('StorePilot contact form', f"From: {data['name']} <{data['email']}>\n\n{data['message']}",
                     to=[settings.CONTACT_EMAIL], reply_to=[data['email']]).send()
        return Response({'message': 'Thank you. We have your message.'})
