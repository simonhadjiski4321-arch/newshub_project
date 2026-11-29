from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Име")
    description = models.TextField(blank=True, verbose_name="Описание")

    class Meta:
        ordering = ["name"]
        verbose_name = "категория"
        verbose_name_plural = "категории"
        constraints = [
            models.CheckConstraint(
                condition=~Q(name=""),
                name="catalog_category_name_not_empty",
            ),
        ]

    def clean(self):
        super().clean()
        self.name = (self.name or "").strip()
        errors = {}
        if not self.name:
            errors["name"] = "Името на категорията не може да е празно."
        else:
            existing = Category.objects.filter(name__iexact=self.name)
            if self.pk:
                existing = existing.exclude(pk=self.pk)
            if existing.exists():
                errors["name"] = "Категория с това име вече съществува."
        if self.description:
            self.description = self.description.strip()
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True, verbose_name="Име")

    class Meta:
        ordering = ["name"]
        verbose_name = "таг"
        verbose_name_plural = "тагове"
        constraints = [
            models.CheckConstraint(
                condition=~Q(name=""),
                name="catalog_tag_name_not_empty",
            ),
        ]

    def clean(self):
        super().clean()
        self.name = (self.name or "").strip()
        if not self.name:
            raise ValidationError({"name": "Името на тага не може да е празно."})
        existing = Tag.objects.filter(name__iexact=self.name)
        if self.pk:
            existing = existing.exclude(pk=self.pk)
        if existing.exists():
            raise ValidationError({"name": "Таг с това име вече съществува."})

    def __str__(self):
        return self.name
