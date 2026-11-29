from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, TagForm
from .models import Category, Tag


def category_list(request):
    return render(request, "catalog/category_list.html", {"categories": Category.objects.all()})


def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("catalog:category_list")
    return render(
        request,
        "catalog/category_form.html",
        {"form": form, "form_title": "Добави категория", "button_text": "Запази категорията"},
    )


def category_update(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("catalog:category_list")
    return render(
        request,
        "catalog/category_form.html",
        {"form": form, "form_title": "Редактирай категория", "button_text": "Запази промените"},
    )


def category_delete(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    article_count = category.articles.count()
    if request.method == "POST":
        if article_count:
            messages.error(request, "Категорията не може да бъде изтрита, докато има новини към нея.")
            return redirect("catalog:category_list")
        try:
            category.delete()
        except ProtectedError:
            messages.error(request, "Категорията не може да бъде изтрита, докато има новини към нея.")
        return redirect("catalog:category_list")
    return render(
        request,
        "catalog/category_confirm_delete.html",
        {"category": category, "article_count": article_count},
    )


def tag_list(request):
    return render(request, "catalog/tag_list.html", {"tags": Tag.objects.all()})


def tag_create(request):
    form = TagForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("catalog:tag_list")
    return render(
        request,
        "catalog/tag_form.html",
        {"form": form, "form_title": "Добави таг", "button_text": "Запази тага"},
    )


def tag_update(request, tag_id):
    tag = get_object_or_404(Tag, pk=tag_id)
    form = TagForm(request.POST or None, instance=tag)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("catalog:tag_list")
    return render(
        request,
        "catalog/tag_form.html",
        {"form": form, "form_title": "Редактирай таг", "button_text": "Запази промените"},
    )


def tag_delete(request, tag_id):
    tag = get_object_or_404(Tag, pk=tag_id)
    if request.method == "POST":
        tag.delete()
        return redirect("catalog:tag_list")
    return render(request, "catalog/tag_confirm_delete.html", {"tag": tag})
