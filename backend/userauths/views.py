import logging

from django.middleware.csrf import get_token
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .cookies import REFRESH_COOKIE, clear_auth_cookies, set_auth_cookies
from .emails import send_password_reset
from .models import User
from .serializers import (
    MyTokenObtainPairSerializer,
    PasswordChangeSerializer,
    PasswordResetSerializer,
    PasswordUpdateSerializer,
    ProfileSerializer,
    RegisterSerializer,
    user_payload,
)

logger = logging.getLogger(__name__)


class CSRFTokenView(APIView):
    """
    Initialise the browser's CSRF cookie and return a masked token
    for the frontend to use in the X-CSRFToken request header.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        csrf_token = get_token(request._request)
        return Response({'csrfToken': csrf_token})


class MyTokenObtainPairView(TokenObtainPairView):
    """
    Login endpoint for browser sessions.

    It sets HttpOnly access/refresh cookies and returns user data only.
    Raw tokens are intentionally not returned to the browser.
    """

    serializer_class = MyTokenObtainPairSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        response = Response({'user': data['user']}, status=status.HTTP_200_OK)

        return set_auth_cookies(
            response=response,
            access_token=data['access'],
            refresh_token=data['refresh'],
            remember_me=data.get('remember_me', False),
        )


class CookieTokenRefreshView(APIView):
    """
    Refresh the browser session from the HttpOnly refresh cookie.

    Rotates the refresh token according to SIMPLE_JWT settings.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE) or request.data.get('refresh')

        if not raw_refresh:
            response = Response({'detail': 'No active session.'}, status=status.HTTP_401_UNAUTHORIZED)
            return clear_auth_cookies(response)

        try:
            refresh = RefreshToken(raw_refresh)
            user_id = refresh.payload.get('user_id')
            user = User.objects.get(id=user_id, is_active=True)

            if getattr(refresh, 'blacklist', None):
                refresh.blacklist()

            refresh.set_jti()
            refresh.set_exp()
            refresh.set_iat()

            access = refresh.access_token
        except (TokenError, User.DoesNotExist):
            response = Response({'detail': 'Session expired.'}, status=status.HTTP_401_UNAUTHORIZED)
            return clear_auth_cookies(response)

        response = Response({'user': user_payload(user)}, status=status.HTTP_200_OK)

        return set_auth_cookies(
            response=response,
            access_token=str(access),
            refresh_token=str(refresh),
            remember_me=True,
        )


class LogoutView(APIView):
    """
    End this browser session by blacklisting the refresh token and clearing cookies.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE) or request.data.get('refresh')

        if raw_refresh:
            try:
                RefreshToken(raw_refresh).blacklist()
            except TokenError:
                pass

        response = Response({'message': 'Signed out.'}, status=status.HTTP_200_OK)
        return clear_auth_cookies(response)


class SessionView(APIView):
    """
    Return the signed-in user's current session data.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'user': user_payload(request.user)})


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

        user = User.objects.filter(
            email__iexact=serializer.validated_data['email'],
            is_active=True,
        ).first()

        if user:
            try:
                send_password_reset(user)
            except Exception:
                logger.exception('Could not send a password reset email')

        return Response({'message': 'If that email has an account, a reset link has been sent.'})


class PasswordChangeView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PasswordChangeSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response = Response({'message': 'Password changed. You can now log in.'})
        return clear_auth_cookies(response)


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    """Read or change the signed-in user's own profile."""

    http_method_names = ['get', 'patch', 'head', 'options']

    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user.profile


class PasswordUpdateAPIView(generics.GenericAPIView):
    """Change your password while signed in. Other devices are signed out."""

    permission_classes = [IsAuthenticated]
    serializer_class = PasswordUpdateSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response = Response({'message': 'Password changed. Please sign in again.'})
        return clear_auth_cookies(response)
