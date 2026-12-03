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

    def test_moderator_can_review_report(self):
        from django.contrib.auth.models import Group
        moderator = get_user_model().objects.create_user(username='moderator', password='StrongTestPass!293')
        moderator.groups.add(Group.objects.get(name='Moderators'))
        self.client.force_login(moderator)
        response = self.client.post(f'/reports/{self.report.pk}/review/', {'status': Report.Status.REVIEWED, 'moderator_notes': 'Checked'})
        self.assertEqual(response.status_code, 302)
        self.report.refresh_from_db()
        self.assertEqual(self.report.status, Report.Status.REVIEWED)
        self.assertEqual(self.report.moderator_notes, 'Checked')

    def test_non_moderator_cannot_open_review_form(self):
        self.client.force_login(self.reporter)
        response = self.client.get(f'/reports/{self.report.pk}/review/')
        self.assertEqual(response.status_code, 403)

    def test_moderator_can_filter_report_queue_by_status(self):
        from django.contrib.auth.models import Group
        moderator = get_user_model().objects.create_user(username='queue_moderator', password='StrongTestPass!293')
        moderator.groups.add(Group.objects.get(name='Moderators'))
        Report.objects.create(reporter=self.reporter, article=self.article, reason=Report.Reason.SPAM, status=Report.Status.DISMISSED)
        self.client.force_login(moderator)

        response = self.client.get('/reports/?status=pending')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([report.pk for report in response.context['reports']], [self.report.pk])
        self.assertEqual(response.context['status_counts']['dismissed'], 1)

    def test_moderator_report_queue_is_paginated(self):
        from django.contrib.auth.models import Group
        moderator = get_user_model().objects.create_user(username='page_moderator', password='StrongTestPass!293')
        moderator.groups.add(Group.objects.get(name='Moderators'))
        for index in range(10):
            Report.objects.create(reporter=self.reporter, article=self.article, reason=Report.Reason.SPAM)
        self.client.force_login(moderator)

        response = self.client.get('/reports/?page=2')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].paginator.count, 11)
        self.assertEqual(len(response.context['reports']), 1)

    def test_report_viewer_without_review_permission_has_no_review_link(self):
        from django.contrib.auth.models import Group, Permission
        viewer = get_user_model().objects.create_user(username='report_viewer', password='StrongTestPass!293')
        group, _ = Group.objects.get_or_create(name='Report viewers')
        view_permission = Permission.objects.get(content_type__app_label='reports', codename='view_report')
        group.permissions.add(view_permission)
        viewer.groups.add(group)
        self.client.force_login(viewer)

        response = self.client.get('/reports/')

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, f'/reports/{self.report.pk}/review/')
