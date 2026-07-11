"""
첫 번째 실전용 구글 애드센스 최적화 AI 포스트 발행 스크립트
- 고수익 수익화 가이드(adsense_strategies/tips.txt) 자동 학습
- WordPress에 드래프트(임시글) 상태로 발행 (삭제 안 함, 검수용)
"""
import os
import sys

# 프로젝트 루트 경로 추가
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.content_generator import ContentGenerator
from src.wp_client import WordPressClient


def main():
    print("🚀 실전용 AdSense 최적화 콘텐츠 생성 시작...")

    # .env 파일 수동 로드
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip()

    openai_key = os.environ.get("OPENAI_API_KEY")
    if not openai_key:
        print("⚠️  OPENAI_API_KEY 환경변수가 설정되지 않았습니다. .env 파일을 채워주세요.")
        return

    # 1. 콘텐츠 생성 모듈 초기화
    generator = ContentGenerator()

    # 2. AI 포스트 생성
    # 참고 디렉토리를 'adsense_strategies'로 설정하여 고수익 가이드라인 학습 유도
    title = "숨은 정부 지원금 조회하고 신청하는 방법 (2026년 보조금24 최신 가이드)"
    keyword = "숨은 정부 지원금 조회"

    print("🤖 AI에게 원고 작성을 의뢰하는 중 (E-E-A-T 및 CTR 극대화 기법 적용)...")
    post_data = generator.generate_post(
        title=title,
        keyword=keyword,
        reference_dir="adsense_strategies",  # adsense_strategies/tips.txt를 자동으로 결합하여 학습
        template_name="informational",
        tone="신뢰감을 주는 전문적인 어조이면서도, 중요한 부분은 가독성 있게 짚어주는 친근한 톤",
        additional_prompt=(
            "1. 본문 초반(H2 시작 전)에 '지원금 유형, 대상 가구, 지원 금액 한도'가 정리된 마크다운 표(Table)를 반드시 작성해 줘.\n"
            "2. 글 중간에 사용자가 클릭하고 싶게 만드는 '👉 내 숨은 지원금 조회하러 가기' 버튼(Gutenberg Buttons 블록)을 HTML로 삽입해 줘."
        )
    )

    if not post_data:
        print("❌ AI 글 생성에 실패했습니다.")
        return

    print("✅ AI 원고 생성 완료!")
    print(f"   - SEO 제목: {post_data.get('seo_title')}")
    print(f"   - 메타 설명: {post_data.get('seo_description')}")

    # 3. 워드프레스 드래프트 등록
    try:
        wp = WordPressClient()
        print("📤 WordPress 임시글 등록 중...")

        wp_post = wp.create_post(
            title=post_data.get("seo_title", title),
            content=post_data.get("content"),
            status="draft",  # 드래프트 상태 유지 (수동 검수용)
            seo_title=post_data.get("seo_title"),
            seo_description=post_data.get("seo_description"),
            seo_keywords=post_data.get("seo_keywords"),
        )

        if wp_post:
            post_id = wp_post.get("id")
            print("\n" + "=" * 60)
            print("🎉 WordPress 드래프트 글 발행 성공!")
            print(f"   - 글 ID: {post_id}")
            print(f"   - 글 제목: {wp_post.get('title', {}).get('rendered')}")
            print(f"   - 편집 링크: https://jinknow.net/wp-admin/post.php?post={post_id}&action=edit")
            print("=" * 60)
            print("💡 이 글은 삭제하지 않고 보존해 두었습니다.")
            print("   위의 편집 링크로 접속하셔서 Rank Math SEO 점수 및 본문 버튼 레이아웃이 어떻게 배치되었는지 확인해 보세요!")
        else:
            print("❌ WordPress 등록 실패")

    except Exception as e:
        print(f"❌ WordPress API 연동 중 예외 발생: {str(e)}")


if __name__ == "__main__":
    main()
