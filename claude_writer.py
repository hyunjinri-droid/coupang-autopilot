import anthropic
import json
from datetime import date


def generate_review_post(products: list[dict]) -> dict:
    """Claude로 생활용품 리뷰 블로그 포스트 생성"""
    client = anthropic.Anthropic()

    today = date.today().strftime("%Y년 %m월 %d일")
    products_json = json.dumps(products, ensure_ascii=False, indent=2)

    prompt = f"""당신은 생활용품 전문 블로거입니다. 아래 쿠팡 생활용품 상품 목록을 바탕으로 자연스럽고 유용한 추천 블로그 포스트를 작성해주세요.

오늘 날짜: {today}

상품 목록:
{products_json}

작성 요구사항:
1. 제목: 오늘의 날짜와 테마를 포함한 매력적인 제목 (예: "2025년 6월 오늘 살 만한 생활용품 5선")
2. 소개 문단: 독자의 공감을 이끄는 짧은 도입부 (2-3문장)
3. 각 상품별 섹션:
   - 상품명을 h3 제목으로
   - 가격과 평점 언급
   - 어떤 상황에서 유용한지 (2-3문장)
   - 장점 bullet 2-3개
   - 구매 링크 텍스트: "👉 쿠팡에서 확인하기" (href는 {"{affiliate_url}"} 플레이스홀더 그대로 둘 것)
4. 마무리 문단: 독자에게 도움이 되길 바라는 인사
5. 면책조항: "이 포스트는 쿠팡파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."

출력 형식: JSON으로만 응답
{{
  "title": "포스트 제목",
  "html_content": "HTML 형식의 본문 전체 (각 상품 링크에 실제 affiliateUrl 삽입)"
}}

중요: html_content 안에서 각 상품의 구매 링크에는 products 배열에 있는 실제 affiliateUrl 값을 href에 넣어주세요."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()

    # JSON 블록 추출
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1])

    result = json.loads(raw)
    return result
