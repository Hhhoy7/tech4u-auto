"""يتأكد من مفاتيح يوتيوب دون رفع شيء: يطبع اسم القناة المفوَّضة."""
import os, sys, requests

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from yt_creds import credentials

t = requests.post("https://oauth2.googleapis.com/token", timeout=30,
                  data={**credentials(), "grant_type": "refresh_token"}).json()
if "access_token" not in t:
    sys.exit(f"فشل التفويض: {t.get('error')} {t.get('error_description', '')}")
r = requests.get("https://www.googleapis.com/youtube/v3/channels", timeout=30,
                 params={"part": "snippet", "mine": "true"},
                 headers={"Authorization": "Bearer " + t["access_token"]}).json()
if not r.get("items"):
    sys.exit(f"لا قناة لهذا التفويض: {r.get('error', {}).get('message', '')}")
print("القناة:", r["items"][0]["snippet"]["title"])
