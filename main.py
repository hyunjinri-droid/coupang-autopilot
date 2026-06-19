#!/usr/bin/env python3
"""쿠팡파트너스 생활용품 자동 포스팅 메인 스크립트"""

import sys
from coupang_api import fetch_daily_products
from claude_writer import generate_review_post
from wordpress_publisher import publish_post


def main():
    print("1/3 쿠팡 생활용품 인기상품 수집 중...")
    products = fetch_daily_products(limit=5)
    if not products:
        print("상품을 가져오지 못했습니다. 종료합니다.")
        sys.exit(1)
    print(f"   {len(products)}개 상품 수집 완료")
    for p in products:
        print(f"   - {p['productName']} ({p['price']:,}원, 평점 {p['rating']})")

    print("\n2/3 Claude로 리뷰 포스트 작성 중...")
    post = generate_review_post(products)
    print(f"   제목: {post['title']}")

    print("\n3/3 WordPress에 발행 중...")
    result = publish_post(post["title"], post["html_content"])
    print(f"   발행 완료: {result['post_url']}")

    print("\n✅ 자동 포스팅 완료!")
    return result


if __name__ == "__main__":
    main()
