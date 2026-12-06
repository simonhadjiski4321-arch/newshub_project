from django.urls import path
from . import views

app_name = "news"

urlpatterns = [
    path("", views.ArticleListView.as_view(), name="article_list"),
    path("saved/", views.SavedArticlesView.as_view(), name="saved_articles"),
    path("<int:article_id>/save/", views.ArticleSaveToggleView.as_view(), name="article_save_toggle"),
    path("<int:article_id>/like/", views.ArticleLikeToggleView.as_view(), name="article_like_toggle"),
    path("create/", views.ArticleCreateView.as_view(), name="article_create"),
    path("latest/", views.ArticleLatestView.as_view(), name="article_latest"),
    path("async-feed/", views.async_article_feed, name="async_article_feed"),
    path("<int:article_id>/edit/", views.ArticleUpdateView.as_view(), name="article_update"),
    path("<int:article_id>/delete/", views.ArticleDeleteView.as_view(), name="article_delete"),
    path("<int:article_id>/", views.ArticleDetailView.as_view(), name="article_detail"),
]
