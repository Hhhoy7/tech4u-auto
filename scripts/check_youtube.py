"""يتأكد من مفاتيح يوتيوب دون رفع شيء: يطبع اسم القناة المفوَّضة."""
import os, sys, requests

missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k)]
if missing:
    sys.exit("ناقص: " + ", ".join(missing))
t = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
    "client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
    "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(), "grant_type": "refresh_token"}).json()
if "access_token" not in t:
    sys.exit(f"فشل التفويض: {t.get('error')} {t.get('error_description', '')}")
r = requests.get("https://www.googleapis.com/youtube/v3/channels", timeout=30,
                 params={"part": "snippet", "mine": "true"},
                 headers={"Authorization": "Bearer " + t["access_token"]}).json()
if not r.get("items"):
    sys.exit(f"لا قناة لهذا التفويض: {r.get('error', {}).get('message', '')}")
print("القناة:", r["items"][0]["snippet"]["title"])
