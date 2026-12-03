from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from catalog.models import Category
from .models import Article
from .tasks import record_article_view

class NewsRequirementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='author', password='StrongTestPass!293')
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
        self.assertEqual(self.client.get(f'/news/{self.article.pk}/edit/').status_code, 200)
    def test_other_user_cannot_edit_article(self):
        other = get_user_model().objects.create_user(username='other', password='StrongTestPass!293')
        self.client.force_login(other)
        self.assertEqual(self.client.get(f'/news/{self.article.pk}/edit/').status_code, 403)
    def test_async_feed_returns_json(self):
        response = self.client.get('/news/async-feed/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['articles'][0]['title'], 'First story')
    def test_popular_sort_orders_by_view_count(self):
        less_popular = Article.objects.create(title='Another story', content='Story body', author_name='A', category=self.category, view_count=1)
        self.article.view_count = 5
        self.article.save(update_fields=['view_count'])
        response = self.client.get('/news/?sort=popular')
        self.assertEqual(response.context['articles'][0], self.article)
        self.assertNotEqual(response.context['articles'][0], less_popular)
    def test_celery_task_atomically_increments_view_count(self):
        result = record_article_view.apply(args=[self.article.pk]).get()
        self.article.refresh_from_db()
        self.assertEqual(result, 1)
        self.assertEqual(self.article.view_count, 1)
    def test_detail_enqueues_view_count_task(self):
        self.client.get(f'/news/{self.article.pk}/')
        self.article.refresh_from_db()
        self.assertEqual(self.article.view_count, 1)
    def test_article_api_list_is_public(self):
        response = self.client.get('/api/articles/', HTTP_ACCEPT='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['id'], self.article.pk)
    def test_article_api_create_sets_owner_and_blocks_other_edits(self):
        self.client.force_login(self.user)
        response = self.client.post('/api/articles/', {'title':'API story','content':'API text','category':self.category.pk,'tags':[]}, content_type='application/json', HTTP_ACCEPT='application/json')
        self.assertEqual(response.status_code, 201)
        created_id = response.json()['id']
        self.assertEqual(Article.objects.get(pk=created_id).owner, self.user)
        other = get_user_model().objects.create_user(username='apiother', password='StrongTestPass!293')
        self.client.force_login(other)
        denied = self.client.patch(f'/api/articles/{created_id}/', {'title':'Hijack'}, content_type='application/json', HTTP_ACCEPT='application/json')
        self.assertEqual(denied.status_code, 403)

    def test_signed_in_reader_can_save_and_remove_an_article(self):
        self.client.force_login(self.user)
        save_url = f'/news/{self.article.pk}/save/'

        saved = self.client.post(save_url, {'next': f'/news/{self.article.pk}/'})
        self.assertEqual(saved.status_code, 302)
        self.assertEqual(saved.url, f'/news/{self.article.pk}/')
        self.assertTrue(self.article.saved_by.filter(pk=self.user.pk).exists())
        saved_list = self.client.get('/news/saved/')
        self.assertEqual(saved_list.status_code, 200)
        self.assertEqual([article.pk for article in saved_list.context['articles']], [self.article.pk])

        removed = self.client.post(save_url, {'next': f'/news/{self.article.pk}/'})
        self.assertEqual(removed.status_code, 302)
        self.assertFalse(self.article.saved_by.filter(pk=self.user.pk).exists())

    def test_saved_news_are_private_to_the_authenticated_reader(self):
        self.article.saved_by.add(self.user)
        other_reader = get_user_model().objects.create_user(username='private_reader', password='StrongTestPass!293')
        self.client.force_login(other_reader)

        response = self.client.get('/news/saved/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['articles']), 0)

    def test_anonymous_reader_cannot_open_or_change_saved_news(self):
        saved_list = self.client.get('/news/saved/')
        self.assertEqual(saved_list.status_code, 302)
        self.client.post(f'/news/{self.article.pk}/save/')
        self.assertFalse(self.article.saved_by.exists())

    def test_save_toggle_rejects_external_redirects(self):
        self.client.force_login(self.user)

        response = self.client.post(f'/news/{self.article.pk}/save/', {'next': 'https://example.org/'})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, f'/news/{self.article.pk}/')

    def test_article_management_links_are_hidden_from_unprivileged_reader(self):
        reader = get_user_model().objects.create_user(
            username='article_reader', password='StrongTestPass!293'
        )
        self.client.force_login(reader)

        response = self.client.get(f'/news/{self.article.pk}/')

        self.assertNotContains(response, f'/news/{self.article.pk}/edit/')
        self.assertNotContains(response, f'/news/{self.article.pk}/delete/')
