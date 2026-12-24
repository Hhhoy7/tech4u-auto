"""مفاتيح يوتيوب من متغيرات البيئة. كل قيمة تُعرف من شكلها، فلا يضر وضعها تحت اسم غير اسمها."""
import os

NAMES = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
SHAPES = {"client_id": lambda v: v.endswith(".apps.googleusercontent.com"),
          "client_secret": lambda v: v.startswith("GOCSPX-"),
          "refresh_token": lambda v: v.startswith("1//")}
LABELS = {"client_id": "Client ID (ينتهي بـ .apps.googleusercontent.com)",
          "client_secret": "Client secret (يبدأ بـ GOCSPX-)",
          "refresh_token": "Refresh token (يبدأ بـ 1//)"}


def credentials(environ=os.environ):
    values = []
    for name in NAMES:
        v = environ.get(name, "").strip()
        if v.split("=", 1)[0].strip() in NAMES:  # لُصق السطر كاملاً مع اسمه
            v = v.split("=", 1)[1]
        values.append(v.strip().strip("\"'").strip())
    found = {k: next((v for v in values if ok(v)), None) for k, ok in SHAPES.items()}
    missing = [LABELS[k] for k, v in found.items() if not v]
    if missing:
        raise SystemExit("لم أجد بين المتغيرات الثلاثة: " + "، ".join(missing))
    return found
