from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import CreateView, DeleteView, ListView, UpdateView, View

from catalog.models import Category, Tag
from comments.forms import CommentForm
from comments.models import Comment
from .forms import ArticleForm
from .models import Article
from .tasks import record_article_view

ARTICLE_SORTS = {"newest": "-created_at", "oldest": "created_at", "title": "title", "popular": "-view_count"}


def article_list(request):
    categories, tags = Category.objects.all(), Tag.objects.all()
    category_id, tag_id = request.GET.get("category", ""), request.GET.get("tag", "")
    query, sort = request.GET.get("q", "").strip(), request.GET.get("sort", "newest")
    articles = Article.objects.select_related("category", "owner").prefetch_related("tags")
    if category_id: articles = articles.filter(category_id=category_id)
    if tag_id: articles = articles.filter(tags__id=tag_id)
    if query: articles = articles.filter(Q(title__icontains=query) | Q(content__icontains=query))
    page_obj = Paginator(articles.order_by(ARTICLE_SORTS.get(sort, "-created_at")), 5).get_page(request.GET.get("page"))
    return render(request, "news/article_list.html", {"articles": page_obj, "page_obj": page_obj, "categories": categories, "tags": tags, "query": query, "current_category": category_id, "current_tag": tag_id, "current_sort": sort if sort in ARTICLE_SORTS else "newest"})


def article_detail(request, article_id):
    article = get_object_or_404(Article.objects.select_related("category", "owner").prefetch_related("tags"), pk=article_id)
    if request.method == "GET":
        record_article_view.delay(article.pk)
    form = CommentForm(request.POST or None)
    if request.user.is_authenticated:
        form.instance.author_name = request.user.get_full_name().strip() or request.user.get_username()
        form.instance.user = request.user
    if request.method == "POST" and request.user.is_authenticated and form.is_valid():
        comment = form.save(commit=False)
        comment.article, comment.user = article, request.user
        comment.author_name = request.user.get_full_name().strip() or request.user.get_username()
        parent_id = request.POST.get("parent_comment_id")
        if parent_id:
            comment.parent_comment = get_object_or_404(Comment, pk=parent_id, article=article)
        try: comment.full_clean()
        except ValidationError as error: form.add_error(None, error)
        else:
            comment.save()
            return redirect(request.path)
    comments = article.comments.filter(parent_comment__isnull=True).select_related("user").prefetch_related("replies__user")
    related = Article.objects.filter(Q(category=article.category) | Q(tags__in=article.tags.all())).exclude(pk=article.pk).distinct().select_related("category").prefetch_related("tags").order_by("-created_at")[:3]
    is_authenticated = request.user.is_authenticated
    is_owner_or_moderator = is_authenticated and (
        request.user.is_superuser
        or article.owner_id == request.user.pk
        or request.user.groups.filter(name="Moderators").exists()
    )
    is_saved = is_authenticated and article.saved_by.filter(pk=request.user.pk).exists()
    return render(request, "news/article_detail.html", {
        "article": article,
        "form": form,
        "comments": comments,
        "related_articles": related,
        "is_saved": is_saved,
        "can_edit_article": is_owner_or_moderator and request.user.has_perm("news.change_article"),
        "can_delete_article": is_owner_or_moderator and request.user.has_perm("news.delete_article"),
    })


class SavedArticlesView(LoginRequiredMixin, ListView):
    template_name = "news/saved_articles.html"
    context_object_name = "articles"
    paginate_by = 10

    def get_queryset(self):
        return self.request.user.saved_articles.select_related("category", "owner").prefetch_related("tags")


class ArticleSaveToggleView(LoginRequiredMixin, View):
    def post(self, request, article_id):
        article = get_object_or_404(Article, pk=article_id)
        saved = article.saved_by.filter(pk=request.user.pk).exists()
        if saved:
            article.saved_by.remove(request.user)
        else:
            article.saved_by.add(request.user)

        next_url = request.POST.get("next", "")
        if not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            next_url = reverse("news:article_detail", kwargs={"article_id": article.pk})
        return redirect(next_url)


class OwnerOrModeratorQuerysetMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.groups.filter(name="Moderators").exists(): return qs
        return qs.filter(owner=user)


class ArticleCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Article
    form_class = ArticleForm
    template_name = "news/article_form.html"
    permission_required = "news.add_article"
    extra_context = {"form_title": "Добави новина", "button_text": "Запази новината"}
    def form_valid(self, form):
        form.instance.owner = self.request.user
        form.instance.author_name = self.request.user.get_full_name().strip() or self.request.user.get_username()
        return super().form_valid(form)
    def get_success_url(self): return reverse("news:article_detail", kwargs={"article_id": self.object.pk})


class ArticleUpdateView(LoginRequiredMixin, PermissionRequiredMixin, OwnerOrModeratorQuerysetMixin, UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = "news/article_form.html"
    permission_required = "news.change_article"
    pk_url_kwarg = "article_id"
    extra_context = {"form_title": "Редактирай новина", "button_text": "Запази промените"}
    def get_success_url(self): return reverse("news:article_detail", kwargs={"article_id": self.object.pk})


class ArticleDeleteView(LoginRequiredMixin, PermissionRequiredMixin, OwnerOrModeratorQuerysetMixin, DeleteView):
    model = Article
    template_name = "news/article_confirm_delete.html"
    permission_required = "news.delete_article"
    pk_url_kwarg = "article_id"
    success_url = "/news/"


def article_latest(request):
    articles = Article.objects.order_by("-created_at")[:3]
    return render(request, "news/article_latest.html", {"articles": articles})
from django.http import JsonResponse
from django.views.generic import ListView

class ArticleListView(ListView):
    model = Article
    template_name = "news/article_list.html"
    context_object_name = "articles"
    paginate_by = 5
    def get_queryset(self):
        self.category_id = self.request.GET.get("category", "")
        self.tag_id = self.request.GET.get("tag", "")
        self.query = self.request.GET.get("q", "").strip()
        self.sort = self.request.GET.get("sort", "newest")
        qs = Article.objects.select_related("category", "owner").prefetch_related("tags")
        if self.category_id: qs = qs.filter(category_id=self.category_id)
        if self.tag_id: qs = qs.filter(tags__id=self.tag_id)
        if self.query: qs = qs.filter(Q(title__icontains=self.query) | Q(content__icontains=self.query))
        return qs.order_by(ARTICLE_SORTS.get(self.sort, "-created_at"))
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"categories": Category.objects.all(), "tags": Tag.objects.all(), "query": self.query, "current_category": self.category_id, "current_tag": self.tag_id, "current_sort": self.sort if self.sort in ARTICLE_SORTS else "newest"})
        return context

class ArticleLatestView(ListView):
    model = Article
    template_name = "news/article_latest.html"
    context_object_name = "articles"
    queryset = Article.objects.order_by("-created_at")[:3]

async def async_article_feed(request):
    """Return the latest three stories using Django's asynchronous ORM iterator."""
    latest = [article async for article in Article.objects.order_by("-created_at")[:3]]
    return JsonResponse({"articles": [{"id": a.pk, "title": a.title, "url": reverse("news:article_detail", kwargs={"article_id": a.pk})} for a in latest]})
