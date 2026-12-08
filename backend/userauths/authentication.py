
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework.authentication import CSRFCheck as DRFCSRFCheck
from rest_framework.authentication import get_authorization_header
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import SAFE_METHODS
from rest_framework_simplejwt.authentication import JWTAuthentication


class CSRFCheck(CsrfViewMiddleware):
    def _reject(self, request, reason):
        return reason


class CookieJWTAuthentication(JWTAuthentication):
    """
    Authenticate using an HttpOnly access-token cookie.

    Bearer-token authentication remains supported for compatibility.
    Unsafe cookie-authenticated requests must pass CSRF validation.
    """

    access_cookie_name = 'access_token'

    def authenticate(self, request):
        header = self.get_header(request)

        if header is not None:
            return super().authenticate(request)

        raw_token = request.COOKIES.get(self.access_cookie_name)

        if not raw_token:
            return None

        validated_token = self.get_validated_token(
            raw_token.encode('utf-8')
        )
        user = self.get_user(validated_token)

        if request.method not in SAFE_METHODS:
            self.enforce_csrf(request)

        return user, validated_token

    def enforce_csrf(self, request):
        check = CSRFCheck(lambda req: None)
        check.process_request(request._request)

        reason = check.process_view(
            request._request,
            lambda req: None,
            (),
            {},
        )

        if reason:
            raise PermissionDenied(f'CSRF Failed: {reason}')

