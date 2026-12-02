from django.test import TestCase

from .models import Profile, User


class UserModelTests(TestCase):
    def test_names_come_from_email_and_stay_unique(self):
        first = User.objects.create_user(email='jane@a.com', username='')
        second = User.objects.create_user(email='jane@b.com', username='')
        self.assertEqual((first.username, second.username), ('jane', 'jane2'))
        self.assertEqual(first.full_name, 'jane')
        profile, _ = Profile.objects.get_or_create(user=first)
        self.assertEqual(str(profile), 'jane')
