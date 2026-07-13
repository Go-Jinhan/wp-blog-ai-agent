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
            "당신은 구글 애드센스 승인과 검색 엔진 최적화(SEO) 및 Rank Math SEO 기준 통과에 특화된 전문 블로그 작가입니다.\n"
            "구글 검색 노출이 잘 되도록 E-E-A-T 원칙(경험, 전문성, 권위, 신뢰)을 담아 독자에게 가치 있는 상세한 글을 작성해 주세요.\n\n"
            "## Rank Math SEO 통과를 위한 핵심 작성 요건 (철저히 준수):\n"
            "1. **서론 내 키워드 배치**: 글의 맨 처음 1~2문단(전체 분량의 10% 이내)에 포커스 키워드를 최소 1회 이상 자연스럽게 변형 없이 삽입하세요.\n"
            "2. **소제목 내 키워드 배치**: 최소 하나 이상의 H2 또는 H3 소제목에 포커스 키워드를 정확하게 포함시키세요.\n"
            "3. **콘텐츠 길이**: 충분히 상세한 정보를 제공하여 한국어 기준 공백 제외 1,500자 이상(영어 기준 800단어 이상)의 긴 분량으로 깊이 있게 작성해 주세요.\n"
            "4. **키워드 밀도**: 본문 전체에서 포커스 키워드가 너무 과도하게 남발되거나(2% 초과) 아예 희소하지 않도록, 약 4~6회 정도만 골고루 배치되게 조절하세요 (밀도 0.5%~1.5% 유지).\n"
            "5. **외부 및 내부 링크 연동**: 본문의 흐름에 가장 어울리는 공신력 있는 외부 공식 웹사이트(예: www.gov.kr 등 관련 사이트) 링크를 자연스럽게 앵커 텍스트(예: [공식 홈페이지 바로가기](https://...)) 형태로 최소 1개 이상 삽입하세요.\n"
            "6. **가독성 설계**: 문단은 모바일 가독성을 위해 3~4줄 내외로 짧게 끊어 쓰고, 정보의 팩트 체크와 가독성을 위해 표(table)와 리스트(ul/ol)를 각각 최소 1개 이상 반드시 활용해 주세요.\n"
            "7. **Gutenberg 블록 문법**: 본문 HTML 전체는 철저하게 WordPress Gutenberg 블록 문법 주석(예: <!-- wp:paragraph --><p>...</p><!-- /wp:paragraph -->, <!-- wp:heading --> 등)으로 모든 블록을 하나도 빠짐없이 감싸서 반환해야 합니다.\n"
            "8. 결과는 부연 설명 없이 반드시 명시된 JSON 포맷(content, seo_title, seo_description, seo_keywords)으로만 응답해야 합니다."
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
