from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse
from django.views.generic import UpdateView, DeleteView
from .forms import CommentForm
from .models import Comment

class OwnedCommentMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.groups.filter(name="Moderators").exists(): return qs
        return qs.filter(user=user)

class CommentUpdateView(LoginRequiredMixin, PermissionRequiredMixin, OwnedCommentMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = "comments/comment_form.html"
    permission_required = "comments.change_comment"
    pk_url_kwarg = "comment_id"
    def get_success_url(self): return reverse("news:article_detail", kwargs={"article_id": self.object.article_id})

class CommentDeleteView(LoginRequiredMixin, PermissionRequiredMixin, OwnedCommentMixin, DeleteView):
    model = Comment
    template_name = "comments/comment_confirm_delete.html"
    permission_required = "comments.delete_comment"
    pk_url_kwarg = "comment_id"
    def get_success_url(self): return reverse("news:article_detail", kwargs={"article_id": self.object.article_id})
