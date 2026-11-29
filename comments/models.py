from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Comment(models.Model):
    article = models.ForeignKey(
        "news.Article",
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Новина",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="news_comments",
        verbose_name="Потребител",
    )
    parent_comment = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
        verbose_name="Отговор на",
    )
    author_name = models.CharField(max_length=80, verbose_name="Име")
    content = models.TextField(max_length=1000, verbose_name="Коментар")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата на създаване")

    class Meta:
        ordering = ["created_at"]
        verbose_name = "коментар"
        verbose_name_plural = "коментари"
        constraints = [
            models.CheckConstraint(condition=~Q(author_name=""), name="comments_author_not_empty"),
            models.CheckConstraint(condition=~Q(content=""), name="comments_content_not_empty"),
        ]

    def clean(self):
        super().clean()
        errors = {}
        self.author_name = (self.author_name or "").strip()
        self.content = (self.content or "").strip()
        if not self.author_name:
            errors["author_name"] = "Моля, въведи името си."
        if not self.content:
            errors["content"] = "Моля, напиши коментар."
        if (
            self.parent_comment_id
            and self.article_id
            and self.parent_comment.article_id != self.article_id
        ):
            errors["parent_comment"] = "Отговорът трябва да е към коментар от същата новина."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"Коментар от {self.author_name}"
