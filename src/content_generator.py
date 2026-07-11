import os
import json
import logging
import yaml
from openai import OpenAI

logger = logging.getLogger(__name__)


class ContentGenerator:
    """OpenAI API를 활용하여 참고 데이터를 학습하고 SEO 최적화된 콘텐츠를 생성하는 모듈"""

    def __init__(self, config_path="config/config.yaml"):
        self.config = self._load_config(config_path)
        self.api_key = os.environ.get("OPENAI_API_KEY")

        if not self.api_key:
            logger.warning("⚠️  OPENAI_API_KEY 환경 변수가 없습니다. AI 글 생성이 제한될 수 있습니다.")

        # OpenAI 클라이언트 초기화
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def _load_config(self, path):
        """설정 파일 로드"""
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        return {}

    def _load_references(self, reference_dir):
        """data/references/{reference_dir} 내의 모든 텍스트 자료를 결합하여 참고 정보로 활용"""
        if not reference_dir:
            return ""

        base_dir = os.path.join("data", "references", reference_dir)
        if not os.path.exists(base_dir):
            logger.warning(f"⚠️  참고 데이터 경로가 존재하지 않습니다: {base_dir}")
            return ""

        ref_texts = []
        for file_name in os.listdir(base_dir):
            file_path = os.path.join(base_dir, file_name)
            if os.path.isfile(file_path) and file_name.endswith((".txt", ".md", ".json")):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        ref_texts.append(f"--- 파일명: {file_name} ---\n{f.read()}\n")
                except Exception as e:
                    logger.error(f"⚠️  파일 읽기 실패 ({file_name}): {str(e)}")

        return "\n".join(ref_texts)

    def _load_template(self, template_name):
        """data/templates/{template_name}.md 템플릿 파일 로드"""
        path = os.path.join("data", "templates", f"{template_name}.md")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        logger.warning(f"⚠️  템플릿을 찾을 수 없습니다. 기본 템플릿을 사용합니다: {path}")
        return ""

    def generate_post(
        self,
        title,
        keyword,
        reference_dir=None,
        template_name="informational",
        tone="친절하고 전문적인 서술형 톤",
        additional_prompt="",
    ):
        """
        AI 모델을 호출하여 참고 자료를 기반으로 한 WordPress 블로그 포스트를 생성합니다.

        Returns:
            dict: {
                "content": "WordPress Gutenberg HTML 본문",
                "seo_title": "SEO 메타 타이틀",
                "seo_description": "SEO 메타 설명",
                "seo_keywords": "포커스 키워드"
            } 또는 None
        """
        if not self.client:
            logger.error("❌ OpenAI 클라이언트가 초기화되지 않았습니다. API 키를 확인하세요.")
            return None

        # 참고 데이터 및 템플릿 로드
        ref_context = self._load_references(reference_dir)
        template_content = self._load_template(template_name)

        # 시스템 지침 작성
        system_prompt = (
            "당신은 구글 애드센스 승인과 검색 엔진 최적화(SEO)에 특화된 전문 블로그 작가입니다.\n"
            "구글 검색 노출이 잘 되도록 E-E-A-T 원칙(경험, 전문성, 권위, 신뢰)을 담아 독자에게 가치 있는 상세한 글을 작성해 주세요.\n\n"
            "## 작성 원칙:\n"
            "1. 문단은 모바일 가독성을 위해 3~4줄 내외로 짧게 끊어 씁니다.\n"
            "2. 'AI가 쓴 것 같은 상투적인 문투(예: ~에 대해 알아보겠습니다, ~입니다 등)'를 탈피하여 신뢰감 있고 풍부한 어휘를 씁니다.\n"
            "3. 본문 내 소제목(H2, H3)에 관련 키워드를 유기적으로 삽입하세요.\n"
            "4. 반드시 WordPress Gutenberg 블록 문법 주석(예: <!-- wp:paragraph --><p>내용</p><!-- /wp:paragraph -->)을 철저히 감싼 HTML로 본문을 작성하세요.\n"
            "5. 정보의 팩트 체크와 명확한 구조적 가독성을 위해 표(table), 리스트(ul/ol)를 1개 이상 적극 활용하세요.\n"
            "6. 결과는 반드시 명시된 JSON 포맷(content, seo_title, seo_description, seo_keywords)으로만 응답해야 합니다."
        )

        # 유저 메시지 조립
        user_message = f"""
## 작성 요구사항:
- **주제/제목**: {title}
- **포커스 키워드**: {keyword}
- **말투/어조**: {tone}

## 글의 골격 구조 (마크다운 템플릿):
\"\"\"
{template_content}
\"\"\"

## 학습/참고용 데이터 (반드시 아래의 팩트와 수치, 통계를 분석하여 반영할 것):
\"\"\"
{ref_context if ref_context else "제공된 참고 데이터 없음. 일반적인 전문 지식을 고도화하여 작성."}
\"\"\"

{f'## 추가 지시사항:\n{additional_prompt}' if additional_prompt else ''}

## 최종 출력 JSON 스키마:
결과는 반드시 아래 구조를 가진 JSON 데이터 형식이어야 하며, 다른 부연 설명이나 마크다운 백틱(```json) 없이 순수 JSON 텍스트로만 반환하십시오.
{{
    "content": "Gutenberg 주석으로 감싸진 HTML 형식의 블로그 본문 내용",
    "seo_title": "포커스 키워드가 전반부에 위치한 매력적인 구글 검색 타이틀 (50자 내외)",
    "seo_description": "클릭률을 높일 수 있는 요약 메타 설명문 (140자 내외)",
    "seo_keywords": "{keyword}"
}}
"""

        try:
            logger.info(f"🤖 AI 블로그 본문 생성 중: '{title}' (모델: {self.config.get('ai', {}).get('openai', {}).get('model', 'gpt-4o')})")
            
            # config에서 모델 옵션 읽기
            ai_config = self.config.get("ai", {}).get("openai", {})
            model = ai_config.get("model", "gpt-4o")
            temperature = ai_config.get("temperature", 0.7)
            max_tokens = ai_config.get("max_tokens", 3000)

            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"}  # JSON 응답 보장
            )

            result_text = response.choices[0].message.content.strip()
            result_json = json.loads(result_text)

            logger.info("🎉 AI 콘텐츠 생성 및 JSON 파싱 완료!")
            return result_json

        except json.JSONDecodeError as je:
            logger.error(f"❌ 응답 JSON 파싱 실패: {str(je)}")
            logger.debug(f"원본 응답 내용: {result_text}")
            return None
        except Exception as e:
            logger.error(f"❌ OpenAI API 호출 중 오류 발생: {str(e)}")
            return None
