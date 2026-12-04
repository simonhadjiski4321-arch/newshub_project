from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError

from .models import UserProfile

User = get_user_model()


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["placeholder"] = "Потребителско име"
        self.fields["password"].widget.attrs["placeholder"] = "Парола"


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        label="Имейл",
        required=True,
        help_text="Използвай адрес, до който имаш достъп.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Потребителско име", "email": "Имейл"}
        error_messages = {
            "username": {
                "required": "Моля, въведи потребителско име.",
                "max_length": "Потребителското име е прекалено дълго.",
                "unique": "Това потребителско име вече е заето.",
            },
        }
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "Избери потребителско име"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs["placeholder"] = "Създай парола"
        self.fields["password2"].widget.attrs["placeholder"] = "Въведи паролата отново"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Профил с този имейл вече съществува.")
        return email


class ProfileForm(forms.ModelForm):
    username_display = forms.CharField(label="Потребителско име", required=False, disabled=True)
    joined_at_display = forms.CharField(label="Дата на регистрация", required=False, disabled=True)

    class Meta:
        model = UserProfile
        fields = ["bio", "interests"]
        labels = {"bio": "За мен", "interests": "Интереси"}
        help_texts = {
            "bio": "Кратко описание, до 500 символа.",
            "interests": "Избери категории, които те интересуват.",
        }
        widgets = {"bio": forms.Textarea(attrs={
            "rows": 4, "maxlength": 500,
            "placeholder": "Сподели накратко какви теми те интересуват...",
        })}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["username_display"].initial = self.instance.user.username
            self.fields["joined_at_display"].initial = self.instance.user.date_joined.strftime("%d.%m.%Y")

    def clean_bio(self):
        bio = self.cleaned_data.get("bio", "").strip()
        if len(bio) > 500:
            raise ValidationError("Описанието може да е до 500 символа.")
        return bio
