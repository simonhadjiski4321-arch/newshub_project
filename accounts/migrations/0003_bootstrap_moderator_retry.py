import os

from django.conf import settings
from django.db import migrations


def add_bootstrap_moderator(apps, schema_editor):
    email = os.environ.get("NEWSHUB_BOOTSTRAP_MODERATOR_EMAIL", "").strip()
    if not email:
        return

    database = schema_editor.connection.alias
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Group = apps.get_model("auth", "Group")
    users = User.objects.using(database).filter(email__iexact=email)

    if users.count() != 1:
        raise RuntimeError(
            "NEWSHUB_BOOTSTRAP_MODERATOR_EMAIL must match exactly one NewsHub account."
        )

    group, _ = Group.objects.using(database).get_or_create(name="Moderators")
    user = users.first()
    user.groups.add(group)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_bootstrap_moderator"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(add_bootstrap_moderator, migrations.RunPython.noop),
    ]
