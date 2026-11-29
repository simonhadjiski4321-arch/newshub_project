from rest_framework import generics, permissions
from .models import Article
from .serializers import ArticleSerializer

class ArticleOwnerOrModerator(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return bool(request.user.is_authenticated and (
            request.user.is_superuser or obj.owner_id == request.user.id
            or request.user.groups.filter(name="Moderators").exists()
        ))

class ArticleListCreateAPI(generics.ListCreateAPIView):
    queryset = Article.objects.select_related("category", "owner").prefetch_related("tags")
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, author_name=self.request.user.get_full_name().strip() or self.request.user.get_username())

class ArticleDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Article.objects.select_related("category", "owner").prefetch_related("tags")
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, ArticleOwnerOrModerator]
