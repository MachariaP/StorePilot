
from django.contrib.auth import get_user_model
from django.middleware.csrf import get_token
from django.test import RequestFactory, TestCase
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken

from .authentication import CookieJWTAuthentication, CSRFCheck


User = get_user_model()


class CookieJWTAuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='cookie-test',
            email='cookie-test@example.com',
            password='StrongTestPassword123!',
        )
        self.access_token = str(
            RefreshToken.for_user(self.user).access_token
        )
        self.authentication = CookieJWTAuthentication()
        self.factory = APIRequestFactory(enforce_csrf_checks=True)

    def make_request(self, method='get', **extra):
        django_request = getattr(self.factory, method)(
            '/api/v1/test/',
            **extra,
        )
        return Request(django_request)

    def test_missing_cookie_returns_none_for_guest(self):
        request = self.make_request()

        self.assertIsNone(
            self.authentication.authenticate(request)
        )

    def test_valid_access_cookie_authenticates_user(self):
        request = self.make_request()
        request.COOKIES['access_token'] = self.access_token

        user, token = self.authentication.authenticate(request)

        self.assertEqual(user, self.user)
        self.assertIsNotNone(token)

    def test_invalid_access_cookie_is_rejected(self):
        request = self.make_request()
        request.COOKIES['access_token'] = 'invalid-token'

        with self.assertRaises(AuthenticationFailed):
            self.authentication.authenticate(request)

    def test_post_without_csrf_token_is_rejected(self):
        request = self.make_request('post')
        request.COOKIES['access_token'] = self.access_token

        with self.assertRaises(PermissionDenied):
            self.authentication.authenticate(request)

    def test_post_with_valid_csrf_token_authenticates_user(self):
        csrf_request = RequestFactory().get('/')

        csrf_check = CSRFCheck(lambda req: None)
        csrf_check.process_request(csrf_request)

        csrf_token = get_token(csrf_request)
        csrf_secret = csrf_request.META['CSRF_COOKIE']

        request = self.make_request(
            'post',
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        request.COOKIES['access_token'] = self.access_token
        request.COOKIES['csrftoken'] = csrf_secret

        user, token = self.authentication.authenticate(request)

        self.assertEqual(user, self.user)
        self.assertIsNotNone(token)

    def test_bearer_token_remains_supported(self):
        request = self.make_request(
            HTTP_AUTHORIZATION=f'Bearer {self.access_token}',
        )

        user, token = self.authentication.authenticate(request)

        self.assertEqual(user, self.user)
        self.assertIsNotNone(token)

