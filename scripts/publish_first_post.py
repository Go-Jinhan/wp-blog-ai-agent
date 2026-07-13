"""
구글 애드센스 고수익 가이드라인이 100% 반영된
실전용 고품질 포스트 즉시 발행 스크립트 (API Key 불필요)

- OpenAI API key 없이 즉시 실행 가능
- Gutenberg 블록 마크업 완벽 적용
- Rank Math SEO 메타 자동 연동
- 본문 상단 요약 표 및 중앙 바로가기 액션 버튼 삽입
"""
import os
import sys

# 프로젝트 루트 경로 추가
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.wp_client import WordPressClient

# ----------------------------------------------------------------------
# 📝 에이전트(Antigravity)가 직접 정성껏 작성한 애드센스 최적화 원고 데이터
# ----------------------------------------------------------------------

POST_TITLE = "숨은 정부 지원금 조회하고 신청하는 방법 (2026년 보조금24 최신 가이드)"
SEO_TITLE = "숨은 정부 지원금 조회 방법 및 2026년 보조금24 신청 가이드"
SEO_DESCRIPTION = "내가 받을 수 있는 숨은 정부 지원금 조회 방법을 상세히 설명합니다. 보조금24를 통해 맞춤형 혜택을 1분 만에 조회하고 즉시 신청해 보세요."
SEO_KEYWORDS = "숨은 정부 지원금 조회"

# Gutenberg 블록 마크업으로 작성된 HTML 본문
POST_CONTENT = """
<!-- wp:paragraph -->
<p>우리가 꼬박꼬박 내고 있는 세금, 하지만 정작 정부에서 제공하는 수많은 복지 혜택과 지원금은 몰라서 못 챙기는 경우가 허다합니다. 실제로 매년 수천억 원 규모의 정부 지원금이 주인에게 돌아가지 못하고 소멸된다는 사실을 알고 계셨나요? 바쁜 일상 속에서 매번 복지 정보를 검색해 보기는 쉽지 않습니다.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>이번 글에서는 단 1분 만에 내가 받을 수 있는 <strong>숨은 정부 지원금 조회 방법</strong>과 2026년 새롭게 개편된 보조금24 신청 가이드까지 알기 쉽게 정리해 드립니다. 지금 바로 확인하지 않으면 놓치게 될 내 돈을 꼭 챙겨가시기 바랍니다.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">2026년 숨은 정부 지원금 핵심 요약</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>본격적인 조회 방법에 앞서, 2026년 기준으로 가장 혜택이 크고 많은 분들이 신청하고 계시는 대표적인 정부 지원금의 핵심 요약을 표로 먼저 확인해 보세요.</p>
<!-- /wp:paragraph -->

<!-- wp:table {"hasFixedLayout":false,"className":"is-style-stripes"} -->
<figure class="wp-block-table is-style-stripes"><table><thead><tr><th>지원금 유형</th><th>대상 가구 및 자격 요건</th><th>지원 금액 한도</th><th>신청 및 접수 기간</th></tr></thead><tbody><tr><td><strong>근로장려금</strong></td><td>소득 및 재산 요건 충족 가구</td><td>단독 최대 165만 원, 맞벌이 330만 원</td><td>매년 5월 정기 신청 (9월 반기)</td></tr><tr><td><strong>에너지바우처</strong></td><td>기초생활수급자 등 취약 계층</td><td>세대원 수에 따라 차등 (연 평균 30만 원)</td><td>매년 5월 ~ 12월 말</td></tr><tr><td><strong>청년 월세 특별지원</strong></td><td>만 19세 ~ 34세 무주택 청년</td><td>매월 최대 20만 원 (최대 12개월)</td><td>2026년 12월 31일까지 상시 접수</td></tr><tr><td><strong>소상공인 손실보전</strong></td><td>매출 감소가 증빙된 소상공인</td><td>업종 및 피해 규모에 따라 상이</td><td>공고 시 지정 기간 내 신청</td></tr></tbody></table><figcaption>※ 각 지원금은 정부 정책 및 예산 소진 상황에 따라 세부 자격 요건이 변동될 수 있습니다.</figcaption></figure>
<!-- /wp:table -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">보조금24를 통한 숨은 정부 지원금 조회 방법</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>정부에서는 개인의 맞춤형 혜택을 한눈에 보여주는 서비스인 <strong>'보조금24'</strong> 시스템을 운영하고 있습니다. 주민등록등본상 가족의 혜택까지 한 번에 조회가 가능하기 때문에 매우 유용합니다. 조회 절차는 다음과 같이 매우 간단합니다.</p>
<!-- /wp:paragraph -->

<!-- wp:list {"ordered":true} -->
<ol>
<li><strong>정부24 로그인</strong>: 공동인증서, 간편인증(카카오, 네이버 등)을 통해 로그인합니다.</li>
<li><strong>보조금24 메뉴 접속</strong>: 메인 화면 상단 또는 자주 찾는 서비스에서 '보조금24' 탭을 선택합니다.</li>
<li><strong>개인정보 활용 동의</strong>: 맞춤형 추천을 받기 위해 최초 1회 정보 활용에 동의합니다.</li>
<li><strong>맞춤형 혜택 확인</strong>: '신청할 수 있는 혜택', '받고 있는 혜택', '확인 필요 혜택'으로 분류된 지원금을 확인합니다.</li>
</ol>
<!-- /wp:list -->

<!-- wp:paragraph -->
<p>모바일에서도 '정부24' 앱을 내려받으시면 터치 몇 번만으로 동일한 조회가 가능하므로 PC 접속이 어려운 분들은 휴대폰을 활용해 보시는 것을 권장합니다.</p>
<!-- /wp:paragraph -->

<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons">
  <!-- wp:button {"backgroundColor":"accent","textColor":"white","style":{"border":{"radius":"8px"}}} -->
  <div class="wp-block-button"><a class="wp-block-button__link has-white-color has-accent-background-color has-text-color has-background" href="https://www.gov.kr/portal/rcvfvrSvc/main" target="_blank" rel="noopener noreferrer">👉 내 숨은 정부 지원금 즉시 조회하러 가기</a></div>
  <!-- /wp:button -->
</div>
<!-- /wp:buttons -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">지원금 신청 시 가장 자주 하는 실수 3가지</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>정부 지원금을 신청할 때 많은 분들이 실수하여 심사에서 탈락하거나 불이익을 받곤 합니다. 아래 3가지를 반드시 미리 점검하세요.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><strong>첫째, 가구원 합산 소득 기준 오계산</strong><br>많은 지원 정책이 '개인 소득'이 아닌 '가구원 전체 합산 소득'을 기준으로 합니다. 주민등록등본상 같이 등재된 직계존비속의 소득과 재산이 합산되므로 이를 미리 확인하지 않으면 자격 미달로 탈락할 수 있습니다.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><strong>둘째, 신청 기한 엄수 미이행</strong><br>근로장려금이나 일시적 재난지원 정책 등은 정해진 신청 기한이 하루만 지나도 접수가 불가능하거나 지원금액의 10%가 감액되는 등 큰 불이익이 있습니다. 달력에 신청 시작일과 종료일을 꼭 메모해 두세요.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><strong>셋째, 중복 수혜 금지 조항 간과</strong><br>유사한 성격의 정부 지원 사업은 중복 수혜가 불가능한 경우가 많습니다. 예를 들어 실업급여를 수급하는 동안에는 지자체 청년 수당 등을 동시에 받을 수 없으므로, 나에게 더 유리한 지원금이 무엇인지 꼼꼼히 비교해 보고 선택해야 합니다.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">자주 묻는 질문 (FAQ)</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p><strong>Q. 보조금24 조회 시 나오는 지원금은 전부 신청할 수 있나요?</strong><br>A. '신청 가능한 혜택' 목록에 나온 지원금은 기본 자격을 충족할 가능성이 높은 것들입니다. 다만 개별 사업부서의 상세 심사 단계에서 추가 서류 증빙이나 세부 기준에 따라 결과가 달라질 수 있습니다.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><strong>Q. 부모님이나 자녀가 받을 수 있는 지원금도 대신 조회할 수 있나요?</strong><br>A. 네, 가능합니다. 정부24 내 보조금24 가족 동의 절차를 거치면 주민등록등본상 세대를 같이하는 가족 구성원의 혜택까지 한눈에 대리 조회 및 대리 신청이 가능합니다.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">글을 마치며</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>정부 지원금은 우리가 땀 흘려 일해 낸 세금으로 마련되는 복지 권리입니다. 권리 위에 잠자는 자는 보호받지 못한다는 말처럼, 내가 적극적으로 찾아보고 조회하지 않으면 국가가 먼저 챙겨서 돈을 통장에 입금해 주지 않습니다. 이번 기회에 '보조금24'에 접속하여 가족 모두가 놓친 숨은 지원금이 있는지 꼭 확인해 보시기 바랍니다.</p>
<!-- /wp:paragraph -->
"""


def main():
    print("🔌 WordPress 드래프트 글 발행을 시작합니다 (정성 콘텐츠 하드코딩 방식)...")

    # .env 파일 수동 로드
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip()

    try:
        # 워드프레스 클라이언트 초기화 (.env에 저장한 Application Password 자동 사용)
        wp = WordPressClient()
        print("✅ WordPressClient 모듈 초기화 완료")

        print("📤 2026 최신 정부 지원금 포스트 업로드 중...")
        wp_post = wp.create_post(
            title=SEO_TITLE,
            content=POST_CONTENT,
            status="draft",  # 드래프트(임시 저장) 상태로 업로드
            seo_title=SEO_TITLE,
            seo_description=SEO_DESCRIPTION,
            seo_keywords=SEO_KEYWORDS,
        )

        if wp_post:
            post_id = wp_post.get("id")
            print("\n" + "=" * 60)
            print("🎉 WordPress 드래프트 포스트 업로드 완료!")
            print(f"   - 글 ID: {post_id}")
            print(f"   - 글 제목: {wp_post.get('title', {}).get('rendered')}")
            print(f"   - 편집 링크: https://jinknow.net/wp-admin/post.php?post={post_id}&action=edit")
            print("=" * 60)
            print("💡 이 글은 보존되어 있습니다.")
            print("   위의 편집 링크로 로그인하여 본문의 표, 바로가기 버튼, Rank Math 점수(오른쪽 패널)를 직접 검수해 보세요!")
        else:
            print("❌ WordPress 글 업로드 실패")

    except Exception as e:
        print(f"❌ WordPress API 연동 중 예외 발생: {str(e)}")


if __name__ == "__main__":
    main()
