
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from .cookies import (
    ACCESS_COOKIE,
    REFRESH_COOKIE,
    clear_auth_cookies,
    set_auth_cookies,
)


User = get_user_model()


class AuthCookieTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='cookie-test',
            email='cookie-test@example.com',
            password='StrongTestPassword123!',
        )

        refresh = RefreshToken.for_user(self.user)
        self.refresh_token = str(refresh)
        self.access_token = str(refresh.access_token)

    @override_settings(DEBUG=False)
    def test_cookies_are_httponly_secure_and_samesite_lax(self):
        response = set_auth_cookies(
            HttpResponse(),
            self.access_token,
            self.refresh_token,
            remember_me=True,
        )

        for name in (ACCESS_COOKIE, REFRESH_COOKIE):
            cookie = response.cookies[name]

            self.assertTrue(cookie['httponly'])
            self.assertTrue(cookie['secure'])
            self.assertEqual(cookie['samesite'], 'Lax')
            self.assertEqual(cookie['path'], '/')

    @override_settings(DEBUG=True)
    def test_cookies_are_not_secure_in_local_development(self):
        response = set_auth_cookies(
            HttpResponse(),
            self.access_token,
            self.refresh_token,
        )

        self.assertFalse(response.cookies[ACCESS_COOKIE]['secure'])
        self.assertFalse(response.cookies[REFRESH_COOKIE]['secure'])

    def test_access_cookie_has_token_based_max_age(self):
        response = set_auth_cookies(
            HttpResponse(),
            self.access_token,
            self.refresh_token,
        )

        self.assertGreater(
            int(response.cookies[ACCESS_COOKIE]['max-age']),
            0,
        )

    def test_remember_me_creates_persistent_refresh_cookie(self):
        response = set_auth_cookies(
            HttpResponse(),
            self.access_token,
            self.refresh_token,
            remember_me=True,
        )

        self.assertGreater(
            int(response.cookies[REFRESH_COOKIE]['max-age']),
            0,
        )

    def test_without_remember_me_refresh_cookie_is_session_cookie(self):
        response = set_auth_cookies(
            HttpResponse(),
            self.access_token,
            self.refresh_token,
            remember_me=False,
        )

        self.assertEqual(
            response.cookies[REFRESH_COOKIE]['max-age'],
            '',
        )

    def test_clear_auth_cookies_removes_both_cookies(self):
        response = set_auth_cookies(
            HttpResponse(),
            self.access_token,
            self.refresh_token,
            remember_me=True,
        )

        clear_auth_cookies(response)

        for name in (ACCESS_COOKIE, REFRESH_COOKIE):
            self.assertEqual(response.cookies[name]['max-age'], '0')

