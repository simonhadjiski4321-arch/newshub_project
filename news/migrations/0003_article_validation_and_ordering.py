from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        ("news", "0002_article_image"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="article",
            options={
                "ordering": ["-created_at"],
                "verbose_name": "новина",
                "verbose_name_plural": "новини",
            },
        ),
        migrations.AddIndex(
            model_name="article",
            index=models.Index(fields=["-created_at"], name="news_article_created_idx"),
        ),
        migrations.AddConstraint(
            model_name="article",
            constraint=models.CheckConstraint(
                condition=~Q(title=""),
                name="news_article_title_not_empty",
            ),
        ),
        migrations.AddConstraint(
            model_name="article",
            constraint=models.CheckConstraint(
                condition=~Q(content=""),
                name="news_article_content_not_empty",
            ),
        ),
        migrations.AddConstraint(
            model_name="article",
            constraint=models.CheckConstraint(
                condition=~Q(author_name=""),
                name="news_article_author_not_empty",
            ),
        ),
    ]
