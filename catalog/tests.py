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
