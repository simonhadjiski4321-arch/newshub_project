from celery import shared_task
from django.db.models import F

from .models import Article


@shared_task
def record_article_view(article_id):
    """Increment article reads outside the request path using an atomic update."""
    return Article.objects.filter(pk=article_id).update(view_count=F("view_count") + 1)
