from django.test import TestCase

from .models import Profile, User


class UserModelTests(TestCase):
    def test_names_come_from_email_and_stay_unique(self):
        first = User.objects.create(email='jane@a.com')
        second = User.objects.create(email='jane@b.com')
        first.save()
        self.assertEqual((first.username, second.username), ('jane', 'jane2'))
        self.assertEqual(first.full_name, 'jane')
        self.assertEqual(str(first.profile), 'jane')
        self.assertEqual(Profile.objects.count(), 2)
