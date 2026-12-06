from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заглавие")
    content = models.TextField(verbose_name="Съдържание")
    image = models.ImageField(upload_to="articles/", blank=True, null=True, verbose_name="Изображение")
    author_name = models.CharField(max_length=80, verbose_name="Автор")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="news_articles",
        verbose_name="Собственик",
    )
    view_count = models.PositiveBigIntegerField(default=0, verbose_name="Преглеждания")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата на създаване")
    category = models.ForeignKey(
        "catalog.Category",
        on_delete=models.PROTECT,
        related_name="articles",
        verbose_name="Категория",
    )
    tags = models.ManyToManyField(
        "catalog.Tag",
        blank=True,
        related_name="articles",
        verbose_name="Тагове",
    )
    saved_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="saved_articles",
        verbose_name="Запазили потребители",
    )
    liked_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="liked_articles",
        through="ArticleLike",
        verbose_name="Харесали потребители",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "новина"
        verbose_name_plural = "новини"
        indexes = [
            models.Index(fields=["-created_at"], name="news_article_created_idx"),
            models.Index(fields=["-view_count"], name="news_article_views_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=~Q(title=""), name="news_article_title_not_empty"),
            models.CheckConstraint(condition=~Q(content=""), name="news_article_content_not_empty"),
            models.CheckConstraint(condition=~Q(author_name=""), name="news_article_author_not_empty"),
        ]

    def clean(self):
        super().clean()
        errors = {}
        for field, message in (
            ("title", "Моля, въведи заглавие."),
            ("content", "Моля, въведи съдържанието на новината."),
            ("author_name", "Моля, въведи името на автора."),
        ):
            value = getattr(self, field, None)
            if value is not None:
                value = value.strip()
                setattr(self, field, value)
                if not value:
                    errors[field] = message
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.title


class ArticleLike(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="likes",
        verbose_name="Новина",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="article_like_records",
        verbose_name="Потребител",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата на харесване")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "харесване на новина"
        verbose_name_plural = "харесвания на новини"
        constraints = [
            models.UniqueConstraint(
                fields=["article", "user"],
                name="news_article_like_once",
            ),
        ]

    def __str__(self):
        return f"{self.user} харесва {self.article}"
