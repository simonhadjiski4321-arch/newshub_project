from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Category, Tag

class CatalogRequirementTests(TestCase):
    def test_category_list_is_public(self):
        self.assertEqual(self.client.get('/catalog/categories/').status_code, 200)
    def test_tag_list_is_public(self):
        self.assertEqual(self.client.get('/catalog/tags/').status_code, 200)
    def test_category_clean_rejects_case_insensitive_duplicate(self):
        Category.objects.create(name='World')
        duplicate = Category(name=' world ')
        with self.assertRaises(Exception): duplicate.full_clean()
    def test_tag_clean_strips_name(self):
        tag = Tag(name='  Local  ')
        tag.full_clean()
        self.assertEqual(tag.name, 'Local')
    def test_category_create_requires_login(self):
        response = self.client.get('/catalog/categories/create/')
        self.assertEqual(response.status_code, 302)

    def test_contributor_can_update_category(self):
        from django.contrib.auth.models import Group
        user = get_user_model().objects.create_user(username='catalogeditor', password='StrongTestPass!293')
        user.groups.add(Group.objects.get(name='Contributors'))
        category = Category.objects.create(name='Old name')
        self.client.force_login(user)
        response = self.client.post(f'/catalog/categories/{category.pk}/edit/', {'name': 'New name', 'description': 'Updated description'})
        self.assertEqual(response.status_code, 302)
        category.refresh_from_db()
        self.assertEqual(category.name, 'New name')

    def test_category_delete_shows_confirmation_and_deletes_without_articles(self):
        from django.contrib.auth.models import Group
        user = get_user_model().objects.create_user(username='catalogdeleter', password='StrongTestPass!293')
        user.groups.add(Group.objects.get(name='Contributors'))
        category = Category.objects.create(name='Temporary')
        self.client.force_login(user)
        confirmation = self.client.get(f'/catalog/categories/{category.pk}/delete/')
        self.assertEqual(confirmation.status_code, 200)
        response = self.client.post(f'/catalog/categories/{category.pk}/delete/')
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Category.objects.filter(pk=category.pk).exists())

    def test_tag_update_and_delete_are_available_to_contributors(self):
        from django.contrib.auth.models import Group
        user = get_user_model().objects.create_user(username='tageditor', password='StrongTestPass!293')
        user.groups.add(Group.objects.get(name='Contributors'))
        tag = Tag.objects.create(name='Old tag')
        self.client.force_login(user)
        update = self.client.post(f'/catalog/tags/{tag.pk}/edit/', {'name': 'New tag'})
        self.assertEqual(update.status_code, 302)
        tag.refresh_from_db()
        self.assertEqual(tag.name, 'New tag')
        confirmation = self.client.get(f'/catalog/tags/{tag.pk}/delete/')
        self.assertEqual(confirmation.status_code, 200)
        deleted = self.client.post(f'/catalog/tags/{tag.pk}/delete/')
        self.assertEqual(deleted.status_code, 302)
        self.assertFalse(Tag.objects.filter(pk=tag.pk).exists())

    def test_catalog_crud_links_are_hidden_without_permissions(self):
        user = get_user_model().objects.create_user(
            username='catalogreader', password='StrongTestPass!293'
        )
        category = Category.objects.create(name='Visible category')
        tag = Tag.objects.create(name='Visible tag')
        self.client.force_login(user)

        categories = self.client.get('/catalog/categories/')
        tags = self.client.get('/catalog/tags/')

        self.assertNotContains(categories, f'/catalog/categories/create/')
        self.assertNotContains(categories, f'/catalog/categories/{category.pk}/edit/')
        self.assertNotContains(categories, f'/catalog/categories/{category.pk}/delete/')
        self.assertNotContains(tags, '/catalog/tags/create/')
        self.assertNotContains(tags, f'/catalog/tags/{tag.pk}/edit/')
        self.assertNotContains(tags, f'/catalog/tags/{tag.pk}/delete/')
