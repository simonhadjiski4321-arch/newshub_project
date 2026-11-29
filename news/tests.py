from django.contrib.auth import get_user_model
from django.test import TestCase
from catalog.models import Category
from .models import Article

class NewsRequirementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='author', password='StrongTestPass!293')
        from django.contrib.auth.models import Group
        self.user.groups.add(Group.objects.get(name='Contributors'))
        self.category = Category.objects.create(name='World')
        self.article = Article.objects.create(title='First story', content='Story body', author_name='Author', owner=self.user, category=self.category)
    def test_article_list_is_public(self):
        self.assertEqual(self.client.get('/news/').status_code, 200)
    def test_article_detail_is_public(self):
        self.assertEqual(self.client.get(f'/news/{self.article.pk}/').status_code, 200)
    def test_article_create_requires_login(self):
        self.assertEqual(self.client.get('/news/create/').status_code, 302)
    def test_article_owner_can_edit(self):
        self.client.force_login(self.user)
        response = self.client.get(f'/news/{self.article.pk}/edit/')
        self.assertEqual(response.status_code, 200)
    def test_other_user_cannot_edit_article(self):
        other = get_user_model().objects.create_user(username='other', password='StrongTestPass!293')
        self.client.force_login(other)
        self.assertEqual(self.client.get(f'/news/{self.article.pk}/edit/').status_code, 403)
    def test_async_feed_returns_json(self):
        response = self.client.get('/news/async-feed/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['articles'][0]['title'], 'First story')


    def test_article_api_list_is_public(self):
        response = self.client.get('/api/articles/', HTTP_ACCEPT='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['id'], self.article.pk)
    def test_article_api_create_sets_owner_and_blocks_other_edits(self):
        from django.contrib.auth.models import Group
        self.client.force_login(self.user)
        response = self.client.post('/api/articles/', {'title':'API story','content':'API text','category':self.category.pk,'tags':[]}, content_type='application/json', HTTP_ACCEPT='application/json')
        self.assertEqual(response.status_code, 201)
        created_id = response.json()['id']
        self.assertEqual(Article.objects.get(pk=created_id).owner, self.user)
        other = get_user_model().objects.create_user(username='apiother', password='StrongTestPass!293')
        self.client.force_login(other)
        denied = self.client.patch(f'/api/articles/{created_id}/', {'title':'Hijack'}, content_type='application/json', HTTP_ACCEPT='application/json')
        self.assertEqual(denied.status_code, 403)
