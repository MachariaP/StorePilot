import logging

from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.views import TokenObtainPairView

from .emails import send_password_reset
from .models import User
from .serializers import (
    MyTokenObtainPairSerializer,
    PasswordChangeSerializer,
    PasswordResetSerializer,
    PasswordUpdateSerializer,
    ProfileSerializer,
    token_pair,
    RegisterSerializer,
)

logger = logging.getLogger(__name__)


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer
    throttle_classes = [ScopedRateThrottle]  # slows password guessing
    throttle_scope = 'login'


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'register'


class PasswordResetRequestView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PasswordResetSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'password_reset'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data['email'], is_active=True).first()
        if user:
            try:
                send_password_reset(user)
            except Exception:  # an error response would reveal that the account exists
                logger.exception('Could not send a password reset email')
        # The same answer either way, so nobody can find out who has an account
        return Response({'message': 'If that email has an account, a reset link has been sent.'})


class PasswordChangeView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PasswordChangeSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'Password changed. You can now log in.'})


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    """Read or change (PATCH) the signed-in user's own profile."""

    http_method_names = ['get', 'patch', 'head', 'options']

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user.profile


class PasswordUpdateAPIView(generics.GenericAPIView):
    """Change your password while signed in. Other devices are signed out; this one gets new tokens."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = PasswordUpdateSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({'message': 'Password changed.', **token_pair(user)})
