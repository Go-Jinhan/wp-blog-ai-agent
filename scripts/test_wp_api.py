"""
WordPress REST API 연결 테스트 스크립트
- 사이트 기본 정보 확인
- 인증 테스트 (Application Password 필요)
- 글 목록 조회
"""
import requests
import json
import sys
import os

# 설정
WP_SITE_URL = "https://jinknow.net"
WP_USERNAME = "user"

# .env 파일이 있으면 수동으로 로드
if os.path.exists(".env"):
    with open(".env", "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

WP_APP_PASSWORD = os.environ.get("WP_APP_PASSWORD", "")


def wp_api_url(route, **params):
    """WordPress REST API URL 생성 (rest_route 쿼리파라미터 방식)"""
    url = f"{WP_SITE_URL}/index.php?rest_route={route}"
    for key, value in params.items():
        url += f"&{key}={value}"
    return url


def test_site_info():
    """사이트 기본 정보 확인 (인증 불필요)"""
    print("=" * 60)
    print("1️⃣  사이트 기본 정보 확인")
    print("=" * 60)

    url = wp_api_url("/")
    resp = requests.get(url, timeout=30)

    if resp.status_code == 200:
        data = resp.json()
        print(f"  ✅ 사이트명: {data.get('name', 'N/A')}")
        print(f"  ✅ 설명: {data.get('description', 'N/A')}")
        print(f"  ✅ URL: {data.get('url', 'N/A')}")
        print(f"  ✅ REST API: 정상 동작")
        return True
    else:
        print(f"  ❌ 연결 실패: HTTP {resp.status_code}")
        return False


def test_public_posts():
    """공개 글 목록 조회 (인증 불필요)"""
    print("\n" + "=" * 60)
    print("2️⃣  공개 글 목록 조회")
    print("=" * 60)

    url = wp_api_url("/wp/v2/posts", per_page=5)
    resp = requests.get(url, timeout=30)

    if resp.status_code == 200:
        posts = resp.json()
        print(f"  ✅ 총 {len(posts)}개 글 조회됨")
        for post in posts:
            title = post.get("title", {}).get("rendered", "제목 없음")
            status = post.get("status", "unknown")
            date = post.get("date", "날짜 없음")
            print(f"     - [{status}] {title} ({date})")
        return True
    else:
        print(f"  ❌ 조회 실패: HTTP {resp.status_code}")
        return False


def test_auth():
    """인증 테스트 (Application Password 필요)"""
    print("\n" + "=" * 60)
    print("3️⃣  인증 테스트 (Application Password)")
    print("=" * 60)

    if not WP_APP_PASSWORD:
        print("  ⚠️  WP_APP_PASSWORD 환경변수가 설정되지 않았습니다.")
        print("  ⚠️  Application Password를 발급받은 후 다음과 같이 실행하세요:")
        print(f'     WP_APP_PASSWORD="xxxx xxxx xxxx xxxx xxxx xxxx" python {sys.argv[0]}')
        return False

    url = wp_api_url("/wp/v2/users/me", context="edit")
    resp = requests.get(url, auth=(WP_USERNAME, WP_APP_PASSWORD), timeout=30)

    if resp.status_code == 200:
        user = resp.json()
        print(f"  ✅ 인증 성공!")
        print(f"     - 사용자명: {user.get('username', 'N/A')}")
        print(f"     - 이름: {user.get('name', 'N/A')}")
        print(f"     - 역할: {user.get('roles', ['N/A'])}")
        print(f"     - 이메일: {user.get('email', 'N/A')}")
        return True
    elif resp.status_code == 401:
        print(f"  ❌ 인증 실패 (401): 비밀번호가 올바르지 않거나 Application Password가 아닙니다.")
        print(f"     응답: {resp.text[:200]}")
        return False
    else:
        print(f"  ❌ 인증 실패: HTTP {resp.status_code}")
        print(f"     응답: {resp.text[:200]}")
        return False


def test_create_draft():
    """테스트 드래프트 글 생성 (인증 필요)"""
    print("\n" + "=" * 60)
    print("4️⃣  테스트 드래프트 글 생성")
    print("=" * 60)

    if not WP_APP_PASSWORD:
        print("  ⚠️  인증 정보 없음 — 건너뜀")
        return False

    url = wp_api_url("/wp/v2/posts")
    data = {
        "title": "[API 테스트] 자동 생성 테스트 글",
        "content": "<!-- wp:paragraph --><p>이 글은 WordPress REST API를 통해 자동 생성된 테스트 글입니다. 확인 후 삭제해주세요.</p><!-- /wp:paragraph -->",
        "status": "draft",
    }

    resp = requests.post(
        url, auth=(WP_USERNAME, WP_APP_PASSWORD), json=data, timeout=30
    )

    if resp.status_code == 201:
        post = resp.json()
        post_id = post.get("id")
        title = post.get("title", {}).get("raw", "제목 없음")
        print(f"  ✅ 드래프트 글 생성 성공!")
        print(f"     - ID: {post_id}")
        print(f"     - 제목: {title}")
        print(f"     - 상태: {post.get('status')}")
        print(f"     - 편집 링크: {WP_SITE_URL}/wp-admin/post.php?post={post_id}&action=edit")

        # 생성한 테스트 글 삭제
        delete_url = wp_api_url(f"/wp/v2/posts/{post_id}", force="true")
        del_resp = requests.delete(
            delete_url, params={"force": True}, auth=(WP_USERNAME, WP_APP_PASSWORD), timeout=30
        )
        if del_resp.status_code == 200:
            print(f"  🗑️  테스트 글 삭제 완료 (ID: {post_id})")
        return True
    else:
        print(f"  ❌ 글 생성 실패: HTTP {resp.status_code}")
        print(f"     응답: {resp.text[:300]}")
        return False


def test_categories():
    """카테고리 목록 조회"""
    print("\n" + "=" * 60)
    print("5️⃣  카테고리 목록 조회")
    print("=" * 60)

    url = wp_api_url("/wp/v2/categories")
    resp = requests.get(url, timeout=30)

    if resp.status_code == 200:
        categories = resp.json()
        print(f"  ✅ 총 {len(categories)}개 카테고리")
        for cat in categories:
            print(f"     - [{cat['id']}] {cat['name']} (slug: {cat['slug']}, 글 수: {cat['count']})")
        return True
    else:
        print(f"  ❌ 조회 실패: HTTP {resp.status_code}")
        return False


def test_plugins():
    """설치된 플러그인 확인 (인증 필요)"""
    print("\n" + "=" * 60)
    print("6️⃣  설치된 플러그인 확인")
    print("=" * 60)

    if not WP_APP_PASSWORD:
        print("  ⚠️  인증 정보 없음 — 건너뜀")
        return False

    url = wp_api_url("/wp/v2/plugins")
    resp = requests.get(url, auth=(WP_USERNAME, WP_APP_PASSWORD), timeout=30)

    if resp.status_code == 200:
        plugins = resp.json()
        print(f"  ✅ 총 {len(plugins)}개 플러그인")
        for plugin in plugins:
            status = "🟢" if plugin.get("status") == "active" else "⚪"
            print(f"     {status} {plugin.get('name', 'N/A')} (v{plugin.get('version', '?')})")
        return True
    else:
        print(f"  ⚠️  플러그인 조회 불가: HTTP {resp.status_code}")
        print(f"     (관리자 권한 또는 별도 엔드포인트 필요할 수 있음)")
        return False


if __name__ == "__main__":
    print("🔌 WordPress REST API 연결 테스트")
    print(f"   사이트: {WP_SITE_URL}")
    print()

    results = {}
    results["사이트 정보"] = test_site_info()
    results["공개 글 조회"] = test_public_posts()
    results["카테고리 조회"] = test_categories()
    results["인증"] = test_auth()
    if results["인증"]:
        results["글 생성/삭제"] = test_create_draft()
        results["플러그인 조회"] = test_plugins()

    print("\n" + "=" * 60)
    print("📊 테스트 결과 요약")
    print("=" * 60)
    for name, passed in results.items():
        icon = "✅" if passed else "❌"
        print(f"  {icon} {name}")
