from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Report(models.Model):
    class Reason(models.TextChoices):
        OFFENSIVE = "offensive", "Обидно съдържание"
        MISLEADING = "misleading", "Подвеждаща информация"
        SPAM = "spam", "Спам"
        OTHER = "other", "Друго"

    class Status(models.TextChoices):
        PENDING = "pending", "Чака преглед"
        REVIEWED = "reviewed", "Прегледан"
        DISMISSED = "dismissed", "Отхвърлен"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="content_reports",
        verbose_name="Подател",
    )
    article = models.ForeignKey(
        "news.Article",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="Новина",
    )
    comment = models.ForeignKey(
        "comments.Comment",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="Коментар",
    )
    reason = models.CharField(max_length=20, choices=Reason.choices, verbose_name="Причина")
    details = models.TextField(max_length=1000, blank=True, verbose_name="Подробности")
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Статус",
    )
    moderator_notes = models.TextField(max_length=1000, blank=True, verbose_name="Бележка от модератор")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата на сигнала")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "сигнал"
        verbose_name_plural = "сигнали"
        permissions = [("review_report", "Can review reports")]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(article__isnull=False, comment__isnull=True)
                    | Q(article__isnull=True, comment__isnull=False)
                ),
                name="reports_one_content_target",
            ),
        ]

    def clean(self):
        super().clean()
        self.details = (self.details or "").strip()
        self.moderator_notes = (self.moderator_notes or "").strip()
        if bool(self.article_id) == bool(self.comment_id):
            raise ValidationError("Сигналът трябва да посочва точно една новина или коментар.")
        if self.comment_id and self.article_id and self.comment.article_id != self.article_id:
            raise ValidationError({"comment": "Коментарът не принадлежи към избраната новина."})

    def __str__(self):
        return f"Сигнал #{self.pk} ({self.get_status_display()})"
