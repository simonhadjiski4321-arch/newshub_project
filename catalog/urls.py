from django.urls import path
from . import views
app_name = "catalog"
urlpatterns = [
    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("categories/create/", views.CategoryCreateView.as_view(), name="category_create"),
    path("categories/<int:category_id>/edit/", views.CategoryUpdateView.as_view(), name="category_update"),
    path("categories/<int:category_id>/delete/", views.CategoryDeleteView.as_view(), name="category_delete"),
    path("tags/", views.TagListView.as_view(), name="tag_list"),
    path("tags/create/", views.TagCreateView.as_view(), name="tag_create"),
    path("tags/<int:tag_id>/edit/", views.TagUpdateView.as_view(), name="tag_update"),
    path("tags/<int:tag_id>/delete/", views.TagDeleteView.as_view(), name="tag_delete"),
]
