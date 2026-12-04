from django import forms

from .models import Report


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["reason", "details"]
        labels = {"reason": "Причина", "details": "Подробности"}
        help_texts = {
            "reason": "Избери най-подходящата причина.",
            "details": "По желание добави контекст, до 1000 символа.",
        }
        error_messages = {
            "reason": {"required": "Моля, избери причина за сигнала."},
        }
        widgets = {
            "details": forms.Textarea(attrs={
                "rows": 4, "maxlength": 1000,
                "placeholder": "Опиши какво се е случило и добави полезен контекст...",
            }),
        }


class ReportModerationForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["status", "moderator_notes"]
        labels = {"status": "Решение", "moderator_notes": "Бележка"}
        widgets = {"moderator_notes": forms.Textarea(attrs={
            "rows": 4, "maxlength": 1000,
            "placeholder": "Добави бележка за предприетото действие...",
        })}
