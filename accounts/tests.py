from django.test import TestCase

from .models import User


class UserModelTest(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(email='user@example.com', password='strongpass123')
        self.assertEqual(user.email, 'user@example.com')
