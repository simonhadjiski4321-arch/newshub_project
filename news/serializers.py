from rest_framework import serializers
from .models import Article

class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ["id", "title", "content", "author_name", "category", "tags", "owner", "created_at"]
        read_only_fields = ["id", "owner", "created_at", "author_name"]
