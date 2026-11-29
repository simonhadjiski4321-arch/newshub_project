from django.contrib.auth import get_user_model
from django.test import TestCase

class AccountRequirementTests(TestCase):
    def test_registration_page_is_public(self):
        self.assertEqual(self.client.get('/accounts/register/').status_code, 200)
    def test_registration_creates_contributor_profile(self):
        response = self.client.post('/accounts/register/', {'username':'reader1','email':'reader@example.com','password1':'StrongTestPass!293','password2':'StrongTestPass!293'})
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username='reader1')
        self.assertTrue(user.groups.filter(name='Contributors').exists())
        self.assertTrue(hasattr(user, 'profile'))
    def test_dashboard_requires_login(self):
        response = self.client.get('/accounts/dashboard/')
        self.assertEqual(response.status_code, 302)
