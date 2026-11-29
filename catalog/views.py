from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import ProtectedError
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from .forms import CategoryForm, TagForm
from .models import Category, Tag

class CatalogFormContextMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"form_title": self.form_title, "button_text": self.button_text})
        return context

class CategoryListView(ListView):
    model = Category
    template_name = "catalog/category_list.html"
    context_object_name = "categories"

class CategoryCreateView(LoginRequiredMixin, PermissionRequiredMixin, CatalogFormContextMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "catalog/category_form.html"
    permission_required = "catalog.add_category"
    success_url = reverse_lazy("catalog:category_list")
    form_title, button_text = "Добави категория", "Запази категорията"

class CategoryUpdateView(LoginRequiredMixin, PermissionRequiredMixin, CatalogFormContextMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "catalog/category_form.html"
    permission_required = "catalog.change_category"
    pk_url_kwarg = "category_id"
    success_url = reverse_lazy("catalog:category_list")
    form_title, button_text = "Редактирай категория", "Запази промените"

class CategoryDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Category
    template_name = "catalog/category_confirm_delete.html"
    permission_required = "catalog.delete_category"
    pk_url_kwarg = "category_id"
    success_url = reverse_lazy("catalog:category_list")
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["article_count"] = self.object.articles.count()
        return context
    def form_valid(self, form):
        if self.object.articles.exists():
            messages.error(self.request, "Категорията не може да бъде изтрита, докато има новини към нея.")
            return self.get(self.request, *self.args, **self.kwargs)
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Категорията не може да бъде изтрита, докато има новини към нея.")
            return self.get(self.request, *self.args, **self.kwargs)

class TagListView(ListView):
    model = Tag
    template_name = "catalog/tag_list.html"
    context_object_name = "tags"

class TagCreateView(LoginRequiredMixin, PermissionRequiredMixin, CatalogFormContextMixin, CreateView):
    model = Tag
    form_class = TagForm
    template_name = "catalog/tag_form.html"
    permission_required = "catalog.add_tag"
    success_url = reverse_lazy("catalog:tag_list")
    form_title, button_text = "Добави таг", "Запази тага"

class TagUpdateView(LoginRequiredMixin, PermissionRequiredMixin, CatalogFormContextMixin, UpdateView):
    model = Tag
    form_class = TagForm
    template_name = "catalog/tag_form.html"
    permission_required = "catalog.change_tag"
    pk_url_kwarg = "tag_id"
    success_url = reverse_lazy("catalog:tag_list")
    form_title, button_text = "Редактирай таг", "Запази промените"

class TagDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Tag
    template_name = "catalog/tag_confirm_delete.html"
    permission_required = "catalog.delete_tag"
    pk_url_kwarg = "tag_id"
    success_url = reverse_lazy("catalog:tag_list")
