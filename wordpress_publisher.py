import requests
import os
import base64
from datetime import date


def publish_post(title: str, html_content: str, tags: list[str] | None = None) -> dict:
    """WordPress REST API로 포스트 발행"""
    base_url = os.environ["WP_BASE_URL"].rstrip("/")
    username = os.environ["WP_USERNAME"]
    app_password = os.environ["WP_APP_PASSWORD"]

    token = base64.b64encode(f"{username}:{app_password}".encode()).decode()
    headers = {
        "Authorization": f"Basic {token}",
        "Content-Type": "application/json",
    }

    today = date.today().strftime("%Y-%m-%d")
    payload = {
        "title": title,
        "content": html_content,
        "status": "publish",
        "categories": [],
        "tags": tags or ["생활용품", "쿠팡", "추천", today],
        "format": "standard",
    }

    resp = requests.post(f"{base_url}/wp-json/wp/v2/posts", json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return {
        "post_id": data.get("id"),
        "post_url": data.get("link"),
        "title": data.get("title", {}).get("rendered", title),
    }
