from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Потребител",
    )
    bio = models.TextField(max_length=500, blank=True, verbose_name="За мен")
    interests = models.ManyToManyField(
        "catalog.Category",
        blank=True,
        related_name="interested_profiles",
        verbose_name="Интереси",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата на регистрация")

    class Meta:
        ordering = ["user__username"]
        verbose_name = "профил"
        verbose_name_plural = "профили"

    def clean(self):
        super().clean()
        self.bio = (self.bio or "").strip()
        if len(self.bio) > 500:
            raise ValidationError({"bio": "Описанието може да е до 500 символа."})

    def __str__(self):
        return f"Профил на {self.user.username}"
