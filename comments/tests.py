from django.contrib.auth import get_user_model
from django.test import TestCase
from catalog.models import Category
from news.models import Article
from .models import Comment

class CommentRequirementTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='commenter', password='StrongTestPass!293')
        from django.contrib.auth.models import Group
        self.user.groups.add(Group.objects.get(name='Contributors'))
        self.other = User.objects.create_user(username='another', password='StrongTestPass!293')
        category = Category.objects.create(name='Local')
        article = Article.objects.create(title='Story', content='Text', author_name='A', category=category)
        self.comment = Comment.objects.create(article=article, user=self.user, author_name='commenter', content='Helpful comment')
    def test_comment_edit_is_owner_only(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(f'/comments/{self.comment.pk}/edit/').status_code, 403)
    def test_owner_can_edit_comment(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(f'/comments/{self.comment.pk}/edit/').status_code, 200)
    def test_anonymous_cannot_post_comment(self):
        count = Comment.objects.count()
        self.client.post(f'/news/{self.comment.article_id}/', {'content':'Anonymous'})
        self.assertEqual(Comment.objects.count(), count)
    def test_authenticated_comment_uses_account_identity(self):
        self.client.force_login(self.user)
        self.client.post(f'/news/{self.comment.article_id}/', {'content':'New comment'})
        created = Comment.objects.latest('pk')
        self.assertEqual(created.user, self.user)
        self.assertEqual(created.author_name, 'commenter')
