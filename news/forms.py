from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Article


class ArticleForm(forms.ModelForm):
    created_at_display = forms.CharField(
        label="Дата на създаване",
        required=False,
        disabled=True,
    )

    class Meta:
        model = Article
        fields = ["title", "content", "category", "tags", "image"]
        labels = {
            "title": "Заглавие",
            "content": "Съдържание",
            "category": "Категория",
            "tags": "Тагове",
            "image": "Снимка към новината",
        }
        help_texts = {
            "title": "Въведи кратко и ясно заглавие.",
            "content": "Напиши съдържанието на новината.",
            "category": "Избери категория за новината.",
            "tags": "Можеш да избереш повече от един таг.",
            "image": "Избери изображение (JPG, PNG или WEBP). Полето не е задължително.",
        }
        error_messages = {
            "title": {
                "required": "Моля, въведи заглавие.",
                "max_length": "Заглавието може да е до 200 символа.",
            },
            "content": {"required": "Моля, въведи съдържанието."},
            "category": {"required": "Моля, избери категория."},
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Например: Нов проект в града"}),
            "content": forms.Textarea(attrs={"rows": 6, "placeholder": "Опиши новината подробно..."}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def clean_title(self):
        value = self.cleaned_data["title"].strip()
        if not value:
            raise ValidationError("Моля, въведи заглавие.")
        return value

    def clean_content(self):
        value = self.cleaned_data["content"].strip()
        if not value:
            raise ValidationError("Моля, въведи съдържанието на новината.")
        return value

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["created_at_display"].initial = timezone.localtime(
                self.instance.created_at
            ).strftime("%d.%m.%Y %H:%M")
        else:
            self.fields.pop("created_at_display")
