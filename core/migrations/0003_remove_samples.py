"""Namuna loyihalarni (rasmsiz, o'zgartirilmagan) va eskirgan namuna matnlarni o'chiradi."""
import json
from pathlib import Path

from django.db import migrations


def forwards(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    SiteText = apps.get_model("core", "SiteText")
    texts = json.loads((Path(__file__).resolve().parent.parent / "content" / "texts.json").read_text(encoding="utf-8"))
    samples = {row[1] for row in texts["uz"]["work"]["items"]}
    Project.objects.filter(title_uz__in=samples, image="").delete()
    SiteText.objects.filter(key__in=["work.note", "rev.note", "rev.q", "rev.name", "rev.role", "prod.note"]).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0002_content_admin")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
