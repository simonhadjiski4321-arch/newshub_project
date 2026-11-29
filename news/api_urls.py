from django.urls import path
from .api import ArticleDetailAPI, ArticleListCreateAPI

app_name = "news_api"
urlpatterns = [
    path("articles/", ArticleListCreateAPI.as_view(), name="article-list"),
    path("articles/<int:pk>/", ArticleDetailAPI.as_view(), name="article-detail"),
]
