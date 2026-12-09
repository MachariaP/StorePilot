
import time

from django.conf import settings
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


ACCESS_COOKIE = 'access_token'
REFRESH_COOKIE = 'refresh_token'

COOKIE_PATH = '/'
COOKIE_SAMESITE = 'Lax'


def _cookie_options():
    return {
        'httponly': True,
        'secure': not settings.DEBUG,
        'samesite': COOKIE_SAMESITE,
        'path': COOKIE_PATH,
    }


def _remaining_lifetime(token, token_class):
    """
    Calculate the remaining lifetime from the actual JWT expiry.
    This keeps cookie expiry aligned with the token expiry.
    """
    validated_token = token_class(token)
    return max(0, int(validated_token['exp'] - time.time()))


def set_auth_cookies(response, access_token, refresh_token, remember_me=False):
    """
    Set HttpOnly authentication cookies.

    Access cookie: expires with the access token.
    Refresh cookie:
      - Remember Me enabled: persistent until the JWT expires.
      - Remember Me disabled: browser-session cookie.
    """
    options = _cookie_options()

    access_max_age = _remaining_lifetime(access_token, AccessToken)
    refresh_max_age = _remaining_lifetime(refresh_token, RefreshToken)

    response.set_cookie(
        ACCESS_COOKIE,
        access_token,
        max_age=access_max_age,
        **options,
    )

    refresh_options = options.copy()

    if remember_me:
        refresh_options['max_age'] = refresh_max_age

    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        **refresh_options,
    )

    return response


def clear_auth_cookies(response):
    """Remove both authentication cookies from the browser."""
    response.delete_cookie(
        ACCESS_COOKIE,
        path=COOKIE_PATH,
        samesite=COOKIE_SAMESITE,
    )

    response.delete_cookie(
        REFRESH_COOKIE,
        path=COOKIE_PATH,
        samesite=COOKIE_SAMESITE,
    )

    return response

