from django.test import TestCase

from .models import Profile, User
from .serializers import MyTokenObtainPairSerializer, ProfileSerializer, RegisterSerializer, user_payload


class UserModelTests(TestCase):
    def test_names_come_from_email_and_stay_unique(self):
        first = User.objects.create(email='jane@a.com')
        second = User.objects.create(email='jane@b.com')
        first.save()

        self.assertEqual((first.username, second.username), ('jane', 'jane2'))
        self.assertEqual(first.full_name, 'jane')
        self.assertEqual(str(first.profile), 'jane')
        self.assertEqual(Profile.objects.count(), 2)


class UserAdminTests(TestCase):
    def test_admin_adds_users_with_hashed_passwords(self):
        self.client.force_login(User.objects.create_superuser(username='boss', email='boss@a.com'))

        for url in ('/admin/userauths/user/', '/admin/userauths/profile/'):
            self.assertEqual(self.client.get(url).status_code, 200)

        password = 'a-long-test-passphrase'

        self.client.post('/admin/userauths/user/add/', {
            'email': 'new@a.com',
            'username': 'new',
            'usable_password': 'true',
            'password1': password,
            'password2': password,
        })

        self.assertTrue(User.objects.get(email='new@a.com').check_password(password))


class SerializerTests(TestCase):
    def test_profile_includes_user_without_secrets(self):
        user = User.objects.create_user(username='sam', email='sam@a.com', password='a-long-test-passphrase')
        data = ProfileSerializer(user.profile).data

        self.assertEqual(data['user']['email'], 'sam@a.com')
        self.assertEqual(set(data['user']), {'id', 'email', 'username', 'full_name', 'phone'})

    def test_user_payload_returns_safe_session_data(self):
        user = User.objects.create_user(
            username='safe',
            email='safe@example.com',
            password='a-long-test-passphrase',
        )

        data = user_payload(user)

        self.assertEqual(data['email'], 'safe@example.com')
        self.assertEqual(data['vendor_id'], 0)
        self.assertNotIn('password', data)


class TokenTests(TestCase):
    def test_token_carries_user_details(self):
        user = User.objects.create_user(username='kim', email='kim@a.com')
        token = MyTokenObtainPairSerializer.get_token(user)

        self.assertEqual((token['email'], token['username'], token['vendor_id']), ('kim@a.com', 'kim', 0))


class RegisterTests(TestCase):
    data = {
        'full_name': 'Ann',
        'email': 'ann@a.com',
        'phone': '0700',
        'password': 'a-long-test-passphrase',
        'password2': 'a-long-test-passphrase',
    }

    def test_register_hashes_password(self):
        serializer = RegisterSerializer(data=self.data)

        self.assertTrue(serializer.is_valid(), serializer.errors)

        user = serializer.save()

        self.assertTrue(user.check_password(self.data['password']))
        self.assertEqual(user.username, 'ann')
        self.assertNotIn('password', serializer.data)

    def test_rejects_mismatched_and_weak_passwords(self):
        for change in ({'password2': 'different-passphrase'}, {'password': '123', 'password2': '123'}):
            self.assertFalse(RegisterSerializer(data={**self.data, **change}).is_valid())
