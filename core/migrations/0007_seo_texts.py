"""SEO: yangi sarlavha va tavsif (kalit so'zlar bilan) mavjud bazaga ham yoziladi."""
import json
from pathlib import Path

from django.db import migrations

TEXTS = Path(__file__).resolve().parent.parent / "content" / "texts.json"


def forwards(apps, schema_editor):
    SiteText = apps.get_model("core", "SiteText")
    T = json.loads(TEXTS.read_text(encoding="utf-8"))
    for key in ("title", "desc"):
        row = SiteText.objects.filter(key=f"meta.{key}").first()
        if not row:
            continue
        for lang in ("uz", "ru", "en"):
            val = T[lang]["meta"][key]
            setattr(row, f"value_{lang}", val)
            if lang == "uz":
                row.value = val
        row.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0006_project_details")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
