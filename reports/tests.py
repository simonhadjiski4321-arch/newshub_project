from django.contrib.auth import get_user_model
from django.test import TestCase
from catalog.models import Category
from news.models import Article
from .models import Report

class ReportRequirementTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.reporter = User.objects.create_user(username='reporter', password='StrongTestPass!293')
        self.other = User.objects.create_user(username='otherreporter', password='StrongTestPass!293')
        category = Category.objects.create(name='Reports')
        self.article = Article.objects.create(title='Story', content='Text', author_name='A', category=category)
        self.report = Report.objects.create(reporter=self.reporter, article=self.article, reason=Report.Reason.SPAM)
    def test_report_detail_is_private_to_reporter(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(f'/reports/{self.report.pk}/').status_code, 404)
    def test_reporter_can_view_own_report(self):
        self.client.force_login(self.reporter)
        self.assertEqual(self.client.get(f'/reports/{self.report.pk}/').status_code, 200)
    def test_report_requires_login(self):
        response = self.client.get(f'/reports/article/{self.article.pk}/new/')
        self.assertEqual(response.status_code, 302)
    def test_report_validation_requires_exactly_one_target(self):
        invalid = Report(reporter=self.reporter, reason=Report.Reason.SPAM)
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError): invalid.full_clean()
