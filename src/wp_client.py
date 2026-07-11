import os
import requests
import logging
from requests.auth import HTTPBasicAuth

# 로그 설정
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class WordPressClient:
    """WordPress REST API 클라이언트 모듈 (Rank Math SEO 지원)"""

    def __init__(self, site_url=None, username=None, app_password=None):
        # 환경 변수 또는 매개변수로부터 설정 로드
        self.site_url = site_url or os.environ.get("WP_SITE_URL")
        self.username = username or os.environ.get("WP_USERNAME")
        self.app_password = app_password or os.environ.get("WP_APP_PASSWORD")

        if not self.site_url or not self.username or not self.app_password:
            raise ValueError(
                "WordPress URL, 사용자명 및 Application Password가 필요합니다. "
                ".env 파일을 구성하거나 생성자 매개변수를 확인하세요."
            )

        # 사이트 URL 정규화 (끝에 슬래시 제거)
        self.site_url = self.site_url.rstrip("/")
        # rest_route 쿼리파라미터 방식 API 베이스 경로 설정
        self.api_base = f"{self.site_url}/index.php?rest_route="
        self.auth = HTTPBasicAuth(self.username, self.app_password)

    def _get_url(self, route):
        """rest_route 형식에 맞게 API 엔드포인트 URL 생성"""
        return f"{self.api_base}={route}"

    def create_post(
        self,
        title,
        content,
        status="draft",
        categories=None,
        tags=None,
        slug=None,
        featured_media_id=None,
        seo_title=None,
        seo_description=None,
        seo_keywords=None,
    ):
        """
        새 블로그 글을 생성합니다. (Rank Math SEO 설정 포함 가능)

        Args:
            title (str): 글 제목
            content (str): 본문 HTML (Gutenberg 블록 형식 권장)
            status (str): 글 상태 ('draft', 'publish', 'pending', 'private')
            categories (list): 카테고리 ID 목록 (예: [1, 3])
            tags (list): 태그 ID 목록 (예: [2, 5])
            slug (str): URL 슬러그 (영문 권장)
            featured_media_id (int): 썸네일로 설정할 미디어 ID
            seo_title (str): Rank Math SEO 전용 검색 노출 제목
            seo_description (str): Rank Math SEO 전용 검색 메타 설명문
            seo_keywords (str): Rank Math SEO 포커스 키워드 (쉼표 구분)
        """
        url = self._get_url("/wp/v2/posts")
        payload = {
            "title": title,
            "content": content,
            "status": status,
        }

        if categories:
            payload["categories"] = categories
        if tags:
            payload["tags"] = tags
        if slug:
            payload["slug"] = slug
        if featured_media_id:
            payload["featured_media"] = featured_media_id

        # Rank Math SEO 메타 필드 셋업
        meta_data = {}
        if seo_title:
            meta_data["rank_math_title"] = seo_title
        if seo_description:
            meta_data["rank_math_description"] = seo_description
        if seo_keywords:
            meta_data["rank_math_focus_keyword"] = seo_keywords

        if meta_data:
            payload["meta"] = meta_data

        try:
            logger.info(f"글 생성 요청 중: {title} (상태: {status})")
            resp = requests.post(url, auth=self.auth, json=payload, timeout=30)

            if resp.status_code == 201:
                post_data = resp.json()
                logger.info(f"🎉 글 생성 성공! ID: {post_data.get('id')}")
                return post_data
            else:
                logger.error(f"❌ 글 생성 실패: HTTP {resp.status_code} - {resp.text}")
                return None
        except Exception as e:
            logger.error(f"❌ 글 생성 중 예외 발생: {str(e)}")
            return None

    def update_post(self, post_id, **fields):
        """기존 글의 정보를 업데이트합니다."""
        url = self._get_url(f"/wp/v2/posts/{post_id}")
        try:
            logger.info(f"글 수정 요청 중 (ID: {post_id})")
            resp = requests.post(url, auth=self.auth, json=fields, timeout=30)
            if resp.status_code == 200:
                logger.info(f"🎉 글 수정 성공! ID: {post_id}")
                return resp.json()
            else:
                logger.error(f"❌ 글 수정 실패: HTTP {resp.status_code} - {resp.text}")
                return None
        except Exception as e:
            logger.error(f"❌ 글 수정 중 예외 발생: {str(e)}")
            return None

    def delete_post(self, post_id, force=False):
        """글을 삭제합니다. force=True일 경우 휴지통을 건너뛰고 바로 영구삭제합니다."""
        url = self._get_url(f"/wp/v2/posts/{post_id}")
        params = {"force": "true" if force else "false"}
        try:
            logger.info(f"글 삭제 요청 중 (ID: {post_id}, 영구삭제: {force})")
            resp = requests.delete(url, auth=self.auth, params=params, timeout=30)
            if resp.status_code == 200:
                logger.info(f"🗑️ 글 삭제 완료 (ID: {post_id})")
                return True
            else:
                logger.error(f"❌ 글 삭제 실패: HTTP {resp.status_code} - {resp.text}")
                return False
        except Exception as e:
            logger.error(f"❌ 글 삭제 중 예외 발생: {str(e)}")
            return False

    def upload_media(self, file_path, file_name=None):
        """이미지 등의 미디어 파일을 워드프레스에 업로드하고 미디어 ID를 반환합니다."""
        if not os.path.exists(file_path):
            logger.error(f"❌ 업로드할 파일이 존재하지 않습니다: {file_path}")
            return None

        url = self._get_url("/wp/v2/media")
        name = file_name or os.path.basename(file_path)

        # 확장자에 따른 Content-Type 지정
        ext = os.path.splitext(name)[1].lower()
        content_type = "image/jpeg"
        if ext == ".png":
            content_type = "image/png"
        elif ext == ".gif":
            content_type = "image/gif"
        elif ext == ".webp":
            content_type = "image/webp"

        headers = {
            "Content-Disposition": f'attachment; filename="{name}"',
            "Content-Type": content_type,
        }

        try:
            logger.info(f"미디어 업로드 중: {name} ({content_type})")
            with open(file_path, "rb") as f:
                resp = requests.post(
                    url, auth=self.auth, headers=headers, data=f.read(), timeout=45
                )

            if resp.status_code == 201:
                media_data = resp.json()
                media_id = media_data.get("id")
                logger.info(f"🎉 미디어 업로드 성공! ID: {media_id}")
                return media_id
            else:
                logger.error(f"❌ 미디어 업로드 실패: HTTP {resp.status_code} - {resp.text}")
                return None
        except Exception as e:
            logger.error(f"❌ 미디어 업로드 중 예외 발생: {str(e)}")
            return None

    def get_categories(self):
        """모든 카테고리 목록을 가져옵니다."""
        url = self._get_url("/wp/v2/categories")
        try:
            resp = requests.get(url, timeout=30)
            if resp.status_code == 200:
                return resp.json()
            return []
        except Exception as e:
            logger.error(f"❌ 카테고리 조회 중 예외 발생: {str(e)}")
            return []

    def create_category(self, name, description=None, slug=None):
        """새 카테고리를 생성합니다."""
        url = self._get_url("/wp/v2/categories")
        payload = {"name": name}
        if description:
            payload["description"] = description
        if slug:
            payload["slug"] = slug

        try:
            resp = requests.post(url, auth=self.auth, json=payload, timeout=30)
            if resp.status_code == 201:
                cat_data = resp.json()
                logger.info(f"🎉 카테고리 생성 성공! ID: {cat_data.get('id')}")
                return cat_data
            return None
        except Exception as e:
            logger.error(f"❌ 카테고리 생성 중 예외 발생: {str(e)}")
            return None
