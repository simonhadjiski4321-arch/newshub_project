import logging

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView, View

from catalog.models import Category, Tag
from comments.forms import CommentForm
from comments.models import Comment
from .context_processors import MONTH_NAMES
from .forms import ArticleForm
from .models import Article
from .tasks import record_article_view

ARTICLE_SORTS = {"newest": "-created_at", "oldest": "created_at", "title": "title", "popular": "-view_count"}
logger = logging.getLogger(__name__)


class ArticleDetailView(DetailView):
    model = Article
    queryset = (
        Article.objects.select_related("category", "owner")
        .prefetch_related("tags")
        .annotate(like_count=Count("liked_by", distinct=True))
    )
    template_name = "news/article_detail.html"
    context_object_name = "article"
    pk_url_kwarg = "article_id"

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            record_article_view.delay(self.object.pk)
        except Exception:
            logger.exception(
                "Could not record a view for article %s", self.object.pk
            )
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if request.user.is_authenticated:
            form.instance.author_name = request.user.get_full_name().strip() or request.user.get_username()
            form.instance.user = request.user
        if request.user.is_authenticated and form.is_valid():
            comment = form.save(commit=False)
            comment.article, comment.user = self.object, request.user
            comment.author_name = request.user.get_full_name().strip() or request.user.get_username()
            parent_id = _positive_id(request.POST.get("parent_comment_id"))
            raw_parent_id = request.POST.get("parent_comment_id", "")
            if raw_parent_id and not parent_id:
                form.add_error(None, "Невалиден коментар за отговор.")
            elif parent_id:
                comment.parent_comment = get_object_or_404(
                    Comment, pk=parent_id, article=self.object
                )
            if not form.errors:
                try:
                    comment.full_clean()
                except ValidationError as error:
                    form.add_error(None, error)
                else:
                    comment.save()
                    return redirect(request.path)
        return self.render_to_response(self.get_context_data(form=form))

    def get_context_data(self, **kwargs):
        form = kwargs.pop("form", None) or CommentForm()
        context = super().get_context_data(**kwargs)
        user = self.request.user
        is_authenticated = user.is_authenticated
        is_owner_or_moderator = is_authenticated and (
            user.is_superuser
            or self.object.owner_id == user.pk
            or user.groups.filter(name="Moderators").exists()
        )
        context.update({
            "form": form,
            "reply_to_id": _positive_id(self.request.POST.get("parent_comment_id", "")),
            "comments": self.object.comments.filter(parent_comment__isnull=True)
                .select_related("user").prefetch_related("replies__user"),
            "comment_count": self.object.comments.count(),
            "related_articles": Article.objects.filter(
                Q(category=self.object.category) | Q(tags__in=self.object.tags.all())
            ).exclude(pk=self.object.pk).distinct().select_related("category")
                .prefetch_related("tags").order_by("-created_at")[:3],
            "is_saved": is_authenticated and self.object.saved_by.filter(pk=user.pk).exists(),
            "is_liked": is_authenticated and self.object.liked_by.filter(pk=user.pk).exists(),
            "can_edit_article": is_owner_or_moderator and user.has_perm("news.change_article"),
            "can_delete_article": is_owner_or_moderator and user.has_perm("news.delete_article"),
        })
        return context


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


class ArticleLikeToggleView(LoginRequiredMixin, View):
    def post(self, request, article_id):
        article = get_object_or_404(Article, pk=article_id)
        if article.liked_by.filter(pk=request.user.pk).exists():
            article.liked_by.remove(request.user)
        else:
            # The through model's unique constraint prevents duplicate likes.
            article.liked_by.add(request.user)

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
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        instance = kwargs.get("instance") or Article()
        kwargs["instance"] = instance
        instance.author_name = (
            self.request.user.get_full_name().strip()
            or self.request.user.get_username()
        )
        return kwargs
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


def _positive_id(value):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return ""
    return str(parsed) if 0 < parsed < 2**63 else ""

class ArticleListView(ListView):
    model = Article
    template_name = "news/article_list.html"
    context_object_name = "articles"
    paginate_by = 5
    def get_queryset(self):
        self.category_id = _positive_id(self.request.GET.get("category", ""))
        self.tag_id = _positive_id(self.request.GET.get("tag", ""))
        self.query = self.request.GET.get("q", "").strip()
        self.sort = self.request.GET.get("sort", "newest")
        raw_month = self.request.GET.get("month", "")
        self.month = ""
        if len(raw_month) == 7 and raw_month[4] == "-" and raw_month[:4].isdigit() and raw_month[5:].isdigit():
            year, month = int(raw_month[:4]), int(raw_month[5:])
            if 1000 <= year <= 9999 and 1 <= month <= 12:
                self.month = raw_month

        qs = Article.objects.select_related("category", "owner").prefetch_related("tags")
        if self.category_id: qs = qs.filter(category_id=int(self.category_id))
        if self.tag_id: qs = qs.filter(tags__id=int(self.tag_id))
        if self.query:
            qs = qs.filter(
                Q(title__icontains=self.query)
                | Q(content__icontains=self.query)
                | Q(author_name__icontains=self.query)
            )
        if self.month:
            year, month = map(int, self.month.split("-"))
            qs = qs.filter(created_at__year=year, created_at__month=month)

        self.show_featured = not (
            self.category_id or self.tag_id or self.query or self.month
            or self.sort != "newest"
        )
        self.featured_article = None
        if self.show_featured:
            self.featured_article = Article.objects.select_related("category", "owner").order_by("-created_at").first()
            if self.featured_article:
                qs = qs.exclude(pk=self.featured_article.pk)
        return qs.order_by(ARTICLE_SORTS.get(self.sort, "-created_at"))
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        featured = self.featured_article if self.show_featured and context["page_obj"].number == 1 else None
        available_months = [
            {"value": date.strftime("%Y-%m"), "label": f"{MONTH_NAMES[date.month - 1]} {date.year}"}
            for date in Article.objects.dates("created_at", "month", order="DESC")
        ]
        context.update({
            "categories": Category.objects.all(),
            "tags": Tag.objects.all(),
            "query": self.query,
            "current_category": self.category_id,
            "current_tag": self.tag_id,
            "current_month": self.month,
            "available_months": available_months,
            "current_sort": self.sort if self.sort in ARTICLE_SORTS else "newest",
            "featured_article": featured,
        })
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
