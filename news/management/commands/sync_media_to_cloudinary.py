from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.files.storage import storages
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Uploads files from MEDIA_ROOT to the configured Cloudinary storage."

    def handle(self, *args, **options):
        if not all(settings.CLOUDINARY_STORAGE.values()):
            raise CommandError(
                "Set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY and "
                "CLOUDINARY_API_SECRET before syncing media."
            )

        media_root = Path(settings.MEDIA_ROOT)
        if not media_root.is_dir():
            raise CommandError(f"Media folder was not found: {media_root}")

        storage = storages["default"]
        uploaded = 0
        already_present = 0

        for source_path in sorted(media_root.rglob("*")):
            if not source_path.is_file():
                continue

            storage_name = source_path.relative_to(media_root).as_posix()
            if storage.exists(storage_name):
                already_present += 1
                continue

            with source_path.open("rb") as source_file:
                storage.save(storage_name, File(source_file, name=storage_name))
            uploaded += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Cloudinary sync complete: {uploaded} uploaded, "
                f"{already_present} already present. Local files were kept."
            )
        )
