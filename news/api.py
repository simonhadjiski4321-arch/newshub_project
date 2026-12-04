from rest_framework import generics, permissions
from .models import Article
from .serializers import ArticleSerializer

class ArticleOwnerOrModerator(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        if request.method == "POST":
            return user.has_perm("news.add_article")
        return True

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        if not user.is_authenticated:
            return False
        if not (user.is_superuser or obj.owner_id == user.id or user.groups.filter(name="Moderators").exists()):
            return False
        if user.is_superuser:
            return True
        if request.method in {"PUT", "PATCH"}:
            return user.has_perm("news.change_article")
        if request.method == "DELETE":
            return user.has_perm("news.delete_article")
        return False

class ArticleListCreateAPI(generics.ListCreateAPIView):
    queryset = Article.objects.select_related("category", "owner").prefetch_related("tags")
    serializer_class = ArticleSerializer
    permission_classes = [ArticleOwnerOrModerator]
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, author_name=self.request.user.get_full_name().strip() or self.request.user.get_username())

class ArticleDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Article.objects.select_related("category", "owner").prefetch_related("tags")
    serializer_class = ArticleSerializer
    permission_classes = [ArticleOwnerOrModerator]
