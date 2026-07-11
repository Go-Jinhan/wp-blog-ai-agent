"""
AI 콘텐츠 생성 및 WordPress 발행을 하나로 통합 테스트하는 드라이버 스크립트
"""
import os
import sys

# 프로젝트 루트 경로를 sys.path에 추가
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.content_generator import ContentGenerator
from src.wp_client import WordPressClient


def main():
    print("🚀 AI 콘텐츠 생성 및 워드프레스 발행 테스트 시작")

    # 1. 환경 변수 체크 (.env 파일에서 자동으로 읽힘)
    # wp_client.py 내부에서 .env 파싱 처리가 없으므로 수동 로드
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip()

    openai_key = os.environ.get("OPENAI_API_KEY")
    if not openai_key:
        print("⚠️  OPENAI_API_KEY 환경변수가 설정되지 않았습니다.")
        print("   AI 글 생성을 완료하려면 .env 파일에 OPENAI_API_KEY를 추가해야 합니다.")
        print("   (WordPress API 연동 테스트까지만 단독 진행 가능)")
        return

    # 테스트용 임시 학습 데이터 폴더 생성
    ref_dir = "test_money_niche"
    ref_path = os.path.join("data", "references", ref_dir)
    os.makedirs(ref_path, exist_ok=True)

    with open(os.path.join(ref_path, "ref_01.txt"), "w", encoding="utf-8") as f:
        f.write(
            "제목: 구글 애드센스 고수익 비법\n"
            "내용: 고수익을 올리기 위해서는 클릭당단가(CPC)가 높은 금융, 주식, 보험 키워드를 공략해야 한다. "
            "단순 정보 나열에 그치지 않고 구체적인 수치(예: '작년 한 해 금융 카테고리 CPC 평균 2.5달러 상승')와 "
            "자신의 실제 경험담이나 노하우를 포함할 때 사용자 체류 시간이 비약적으로 증가한다."
        )

    # 2. AI 콘텐츠 생성 모듈 초기화
    generator = ContentGenerator()
    print("✅ ContentGenerator 모듈 초기화 완료")

    # 3. AI 글 생성 테스트
    post_title = "[AI 자동생성] 직장인을 위한 구글 애드센스 고수익 입문 가이드"
    post_keyword = "구글 애드센스 고수익"

    generated_data = generator.generate_post(
        title=post_title,
        keyword=post_keyword,
        reference_dir=ref_dir,
        template_name="informational",
        tone="전문적이면서도 초보자가 읽기 편한 친근한 말투",
        additional_prompt="본문 내에 '금융 키워드'와 '체류 시간'의 상관관계를 보여주는 깔끔한 HTML 표를 하나 추가해줘."
    )

    if not generated_data:
        print("❌ AI 글 생성 실패")
        return

    print("✅ AI 글 생성 성공!")
    print(f"   - 생성된 SEO 제목: {generated_data.get('seo_title')}")
    print(f"   - 생성된 SEO 설명: {generated_data.get('seo_description')}")
    print(f"   - 본문 길이: {len(generated_data.get('content', ''))} 글자")

    # 4. 워드프레스 드래프트 업로드 테스트
    try:
        wp = WordPressClient()
        print("✅ WordPressClient 모듈 초기화 완료")

        print("📤 생성된 AI 포스트를 WordPress 드래프트로 업로드하는 중...")
        wp_post = wp.create_post(
            title=generated_data.get("seo_title", post_title),
            content=generated_data.get("content"),
            status="draft",
            seo_title=generated_data.get("seo_title"),
            seo_description=generated_data.get("seo_description"),
            seo_keywords=generated_data.get("seo_keywords"),
        )

        if wp_post:
            post_id = wp_post.get("id")
            print(f"🎉 WordPress 드래프트 발행 성공! ID: {post_id}")
            print(f"🔗 편집 페이지 주소: https://jinknow.net/wp-admin/post.php?post={post_id}&action=edit")
            
            # 테스트 완료 후 원본 보존을 원하면 주석 처리
            print("🧹 테스트 완료로 생성한 임시 포스트를 삭제합니다...")
            wp.delete_post(post_id, force=True)
        else:
            print("❌ WordPress 글 업로드 실패")

    except Exception as e:
        print(f"❌ WordPress 업로드 중 예외 발생: {str(e)}")


if __name__ == "__main__":
    main()
