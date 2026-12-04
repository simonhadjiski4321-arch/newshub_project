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

    def test_login_and_logout_work_through_post_requests(self):
        user = get_user_model().objects.create_user(username='reader2', password='StrongTestPass!293')
        login = self.client.post('/accounts/login/', {'username': user.username, 'password': 'StrongTestPass!293'})
        self.assertEqual(login.status_code, 302)
        self.assertTrue(self.client.session.get('_auth_user_id'))
        logout = self.client.post('/accounts/logout/')
        self.assertEqual(logout.status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_user_can_update_own_profile(self):
        user = get_user_model().objects.create_user(username='profileuser', password='StrongTestPass!293')
        self.client.force_login(user)
        response = self.client.post('/accounts/profile/', {'bio': '  Нов читателски профил  ', 'interests': []})
        self.assertEqual(response.status_code, 302)
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.bio, 'Нов читателски профил')

    def test_contributor_group_has_no_report_review_permission(self):
        from django.contrib.auth.models import Group
        contributor = Group.objects.get(name='Contributors')
        moderator = Group.objects.get(name='Moderators')
        self.assertFalse(contributor.permissions.filter(codename='review_report').exists())
        self.assertTrue(moderator.permissions.filter(codename='review_report').exists())
        self.assertTrue(contributor.permissions.filter(codename='add_article').exists())
        self.assertFalse(contributor.permissions.filter(content_type__app_label='catalog', codename__in={
            'add_category', 'change_category', 'delete_category',
            'add_tag', 'change_tag', 'delete_tag',
        }).exists())

    def test_navigation_hides_write_links_without_permissions(self):
        user = get_user_model().objects.create_user(
            username='read_only', password='StrongTestPass!293'
        )
        self.client.force_login(user)

        response = self.client.get('/news/')

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'href="/news/create/"')
        self.assertNotContains(response, 'href="/reports/"')
