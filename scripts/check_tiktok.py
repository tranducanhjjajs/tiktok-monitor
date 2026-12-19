import json
import re
from datetime import datetime, timezone, timedelta
import requests

USERNAMES = ["coniuthayhai8a"]
VN_TZ = timezone(timedelta(hours=7))

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
}

def check_account(username: str) -> dict:
    url = f"https://www.tiktok.com/@{username}"
    checked_at = datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S")
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code == 404:
            return {
                "username": username,
                "status": "not_found",
                "followers": None,
                "checked_at": checked_at,
                "note": "HTTP 404",
            }
        match = re.search(
            r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>',
            r.text,
        )
        if not match:
            return {
                "username": username,
                "status": "error",
                "followers": None,
                "checked_at": checked_at,
                "note": "Bị chặn hoặc không đọc được dữ liệu",
            }
        data = json.loads(match.group(1))
        user_detail = data.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail", {})
        status_code = user_detail.get("statusCode")
        if status_code in (10202, 10221):
            return {
                "username": username,
                "status": "not_found",
                "followers": None,
                "checked_at": checked_at,
                "note": f"statusCode={status_code}",
            }
        user_info = user_detail.get("userInfo", {})
        stats = user_info.get("stats", {})
        return {
            "username": username,
            "status": "active",
            "followers": stats.get("followerCount"),
            "checked_at": checked_at,
            "note": "",
        }
    except Exception as e:
        return {
            "username": username,
            "status": "error",
            "followers": None,
            "checked_at": checked_at,
            "note": str(e),
        }

def main():
    results = [check_account(u) for u in USERNAMES]
    output = {
        "updated_at": datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S"),
        "accounts": results,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
