from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver
ROLE_PERMISSIONS = {
    "Contributors": {
        "news": {"view_article", "add_article", "change_article", "delete_article"},
        "comments": {"view_comment", "add_comment", "change_comment", "delete_comment"},
        "catalog": {"view_category", "view_tag"},
        "reports": {"add_report"},
    },
    "Moderators": {
        "news": {"view_article", "change_article", "delete_article"},
        "comments": {"view_comment", "change_comment", "delete_comment"},
        "catalog": {"view_category", "add_category", "change_category", "delete_category", "view_tag", "add_tag", "change_tag", "delete_tag"},
        "reports": {"add_report", "view_report", "change_report", "delete_report", "review_report"},
    },
}
@receiver(post_migrate, dispatch_uid="accounts_create_default_groups")
def create_default_groups(sender, **kwargs):
    if sender.label not in {"accounts", "news", "comments", "catalog", "reports"}: return
    for group_name, app_permissions in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        if group_name == "Contributors":
            stale_catalog_permissions = Permission.objects.filter(
                content_type__app_label="catalog",
                codename__in={"add_category", "change_category", "delete_category", "add_tag", "change_tag", "delete_tag"},
            )
            group.permissions.remove(*stale_catalog_permissions)
        for app_label, codenames in app_permissions.items():
            group.permissions.add(*Permission.objects.filter(content_type__app_label=app_label, codename__in=codenames))
