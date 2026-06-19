import hmac
import hashlib
import time
import requests
import os
from datetime import datetime, timezone


PARTNER_ID = "AF1753457"
BASE_URL = "https://api-gateway.coupang.com"


def _make_hmac_signature(method: str, url_path: str, query: str, secret_key: str) -> tuple[str, str]:
    datetime_str = datetime.now(timezone.utc).strftime("%y%m%dT%H%M%SZ")
    message = datetime_str + method + url_path + query
    signature = hmac.new(secret_key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()
    return datetime_str, signature


def _auth_header(method: str, url_path: str, query: str = "") -> dict:
    access_key = os.environ["COUPANG_ACCESS_KEY"]
    secret_key = os.environ["COUPANG_SECRET_KEY"]
    datetime_str, signature = _make_hmac_signature(method, url_path, query, secret_key)
    return {
        "Authorization": f"CEA algorithm=HmacSHA256, access-key={access_key}, signed-date={datetime_str}, signature={signature}",
        "Content-Type": "application/json;charset=UTF-8",
    }


def get_best_products(category_id: str = "HOUSEHOLD", limit: int = 5) -> list[dict]:
    """생활용품 인기상품 조회 (베스트 카테고리)"""
    # 쿠팡파트너스 베스트 카테고리 API
    url_path = f"/v2/providers/affiliate_open_api/apis/openapi/products/bestcategories/{category_id}"
    query = ""
    headers = _auth_header("GET", url_path, query)
    resp = requests.get(BASE_URL + url_path, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    products = data.get("data", {}).get("productData", [])
    return products[:limit]


def get_product_link(product_id: str) -> str:
    """쿠팡파트너스 딥링크 생성"""
    url_path = "/v2/providers/affiliate_open_api/apis/openapi/links"
    query = ""
    payload = {
        "coupangUrls": [f"https://www.coupang.com/vp/products/{product_id}"]
    }
    headers = _auth_header("POST", url_path, query)
    resp = requests.post(BASE_URL + url_path, json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    links = data.get("data", {}).get("shortenUrls", [])
    return links[0] if links else f"https://www.coupang.com/vp/products/{product_id}"


def fetch_daily_products(limit: int = 5) -> list[dict]:
    """오늘의 추천 생활용품 수집 (링크 포함)"""
    # 생활용품 카테고리 ID: 1 (홈/생활) — 실제 카테고리는 API 문서 참조
    # 여기서는 베스트 카테고리 API 대신 검색 API 사용
    url_path = "/v2/providers/affiliate_open_api/apis/openapi/products/search"
    query = "keyword=%EC%83%9D%ED%99%9C%EC%9A%A9%ED%92%88&limit=20&subId=daily"
    headers = _auth_header("GET", url_path, query)
    resp = requests.get(f"{BASE_URL}{url_path}?{query}", headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    products = data.get("data", {}).get("productData", [])
    result = []
    for p in products[:limit]:
        try:
            affiliate_url = get_product_link(str(p.get("productId", "")))
        except Exception:
            affiliate_url = p.get("productUrl", "")
        result.append({
            "productId": p.get("productId"),
            "productName": p.get("productName", ""),
            "price": p.get("productPrice", 0),
            "rating": p.get("productRating", 0),
            "reviewCount": p.get("productReviewCount", 0),
            "imageUrl": p.get("productImage", ""),
            "affiliateUrl": affiliate_url,
            "categoryName": p.get("categoryName", "생활용품"),
        })
    return result
