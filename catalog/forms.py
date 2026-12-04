from django import forms
from django.core.exceptions import ValidationError

from .models import Category, Tag


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "description"]
        help_texts = {
            "name": "Въведи уникално име за категорията.",
            "description": "Описанието не е задължително.",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Например: Технологии"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Кратко описание на категорията..."}),
        }
        error_messages = {
            "name": {
                "required": "Моля, въведи име на категорията.",
                "max_length": "Името може да е до 50 символа.",
                "unique": "Категория с това име вече съществува.",
            },
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if not name:
            raise ValidationError("Моля, въведи име на категорията.")
        existing = Category.objects.filter(name__iexact=name)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise ValidationError("Категория с това име вече съществува.")
        return name

    def clean_description(self):
        return self.cleaned_data.get("description", "").strip()


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ["name"]
        help_texts = {"name": "Въведи уникално име за тага."}
        widgets = {"name": forms.TextInput(attrs={"placeholder": "Например: Наука"})}
        error_messages = {
            "name": {
                "required": "Моля, въведи име на тага.",
                "max_length": "Името може да е до 30 символа.",
                "unique": "Таг с това име вече съществува.",
            },
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if not name:
            raise ValidationError("Моля, въведи име на тага.")
        existing = Tag.objects.filter(name__iexact=name)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise ValidationError("Таг с това име вече съществува.")
        return name
