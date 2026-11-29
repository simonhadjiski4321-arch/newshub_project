from django.urls import path
from . import views

app_name = "comments"

urlpatterns = [
    path("<int:comment_id>/edit/", views.CommentUpdateView.as_view(), name="comment_update"),
    path("<int:comment_id>/delete/", views.CommentDeleteView.as_view(), name="comment_delete"),
]
