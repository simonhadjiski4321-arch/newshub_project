from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        labels = {"content": "Коментар"}
        error_messages = {"content": {"required": "Моля, напиши коментар.", "max_length": "Коментарът може да е до 1000 символа."}}
        widgets = {"content": forms.Textarea(attrs={"placeholder": "Напиши коментар...", "rows": 4})}
    def clean_content(self):
        value = self.cleaned_data["content"].strip()
        if not value: raise forms.ValidationError("Моля, напиши коментар.")
        return value
