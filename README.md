<div align="center">

# 📝 WP Blog AI Agent

**OpenAI로 SEO 최적화 글을 생성하고, WordPress REST API로 Rank Math 메타까지 한 번에 발행하는 블로그 자동화 에이전트**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white&labelColor=3776AB)
![OpenAI](https://img.shields.io/badge/OpenAI-gpt--4o-412991?logo=openai&logoColor=white&labelColor=412991)
![WordPress](https://img.shields.io/badge/WordPress-REST%20API-21759B?logo=wordpress&logoColor=white&labelColor=21759B)
![Rank Math](https://img.shields.io/badge/Rank%20Math-SEO-F5A623?labelColor=F5A623)
![Gutenberg](https://img.shields.io/badge/Gutenberg-Block%20Markup-1E1E1E?logo=wordpress&logoColor=white&labelColor=1E1E1E)
![Status](https://img.shields.io/badge/status-prototype-orange?labelColor=EA580C)

</div>

---

## 📌 프로젝트 개요

블로그 운영에서 반복되는 **주제 조사 → 초안 작성 → SEO 세팅 → 워드프레스 업로드** 과정을 자동화하는 파이프라인입니다.

- 참고 자료(`data/references`)와 글 골격 템플릿(`data/templates`)을 LLM에 주입해 **근거 기반의 글**을 생성합니다.
- 시스템 프롬프트에 **Rank Math SEO 체크리스트**(키워드 위치·밀도, 글 길이, 외부 링크, 표/리스트 등)를 내장해 SEO 점수를 통과하도록 유도합니다.
- 결과물은 **Gutenberg 블록 문법 HTML + SEO 메타(JSON)** 로 반환되며, WordPress에 **초안(draft)** 으로 안전하게 업로드됩니다.

> 현재는 프로토타입 단계로, CLI 스크립트 단위로 실행합니다. (스케줄링·멀티 프로바이더는 [로드맵](#-로드맵) 참고)

## ✨ 주요 기능

| 기능 | 설명 | 위치 |
| --- | --- | --- |
| 🤖 AI 글 생성 | OpenAI Chat Completions + `json_object` 응답 포맷으로 본문/SEO 메타를 구조화해 수신 | `src/content_generator.py` |
| 📚 참고 데이터 주입 | 지정 폴더의 `.txt` `.md` `.json` 파일을 모두 읽어 프롬프트에 팩트 근거로 결합 | `_load_references` |
| 🧩 템플릿 기반 구성 | `data/templates/{name}.md` 골격(서론·표·팁·FAQ·결론)을 따라 작성 | `_load_template` |
| 🎯 Rank Math 최적화 | 서론 키워드, H2/H3 키워드, 밀도 0.5~1.5%, 1,500자 이상, 외부 링크 등을 프롬프트로 강제 | `generate_post` |
| 🚀 WordPress 발행 | 글 생성·수정·삭제, 미디어 업로드, 카테고리 조회/생성 | `src/wp_client.py` |
| 🔎 SEO 메타 연동 | `rank_math_title` / `rank_math_description` / `rank_math_focus_keyword` 자동 설정 | `create_post` |
| ⚙️ 설정 분리 | 모델·온도·토큰·발행 기본값을 `config.yaml`로 관리 | `config/config.yaml` |
| 🧪 연동 테스트 스크립트 | REST API 연결·인증, AI 생성→업로드→정리까지 E2E 검증 | `scripts/` |

## 🏗️ 아키텍처

```mermaid
flowchart LR
    subgraph Input["입력"]
        A[주제 / 포커스 키워드]
        B[(data/references<br/>참고 자료)]
        C[(data/templates<br/>글 골격)]
        D[config/config.yaml]
    end

    subgraph Core["src/"]
        E[ContentGenerator]
        F[WordPressClient]
    end

    G{{OpenAI API<br/>gpt-4o}}
    H[(WordPress<br/>+ Rank Math)]

    A --> E
    B --> E
    C --> E
    D --> E
    E <-->|프롬프트 / JSON 응답| G
    E -->|content, seo_title,<br/>seo_description, seo_keywords| F
    F -->|REST API<br/>Application Password| H
```

## 🔄 워크플로우

```mermaid
sequenceDiagram
    participant U as 사용자 / 스크립트
    participant CG as ContentGenerator
    participant AI as OpenAI API
    participant WP as WordPressClient
    participant WS as WordPress (Rank Math)

    U->>CG: generate_post(title, keyword, reference_dir, template)
    CG->>CG: 참고 자료·템플릿 로드, 프롬프트 조립
    CG->>AI: system(SEO 규칙) + user(요구사항) 전송
    AI-->>CG: JSON {content, seo_title, seo_description, seo_keywords}
    CG-->>U: 생성 결과 dict
    U->>WP: create_post(status="draft", seo_*)
    WP->>WS: POST /wp/v2/posts (meta: rank_math_*)
    WS-->>WP: 201 Created (post id)
    WP-->>U: 편집 링크로 검수
```

## 🛠️ 기술 스택

| 구분 | 기술 | 용도 |
| --- | --- | --- |
| Language | Python 3 | 전체 구현 |
| LLM | OpenAI API (`gpt-4o`) | 글 생성 (JSON 모드) |
| CMS | WordPress REST API | 글/미디어/카테고리 관리 (`index.php?rest_route=` 방식) |
| SEO | Rank Math | 메타 필드 연동 |
| HTTP | `requests` | API 통신, Basic Auth(Application Password) |
| Config | `PyYAML` | 모델·발행 설정 |
| 콘텐츠 포맷 | Gutenberg 블록 HTML, Markdown 템플릿 | 본문·골격 |

> `requirements.txt`에는 `anthropic`, `beautifulsoup4`, `pillow`, `schedule`, `python-dotenv`도 포함되어 있으나, 현재 코드에서는 아직 사용하지 않습니다(확장 예정 항목).

## 📁 폴더 구조

```text
wp-blog-ai-agent/
├── config/
│   └── config.yaml                # 블로그·AI·SEO 설정
├── data/
│   ├── references/
│   │   └── adsense_strategies/
│   │       └── tips.txt           # 애드센스 글쓰기 가이드(참고 자료 예시)
│   └── templates/
│       └── informational.md       # 정보성 글 골격 템플릿
├── scripts/
│   ├── test_wp_api.py             # WordPress REST 연결·인증·CRUD 점검
│   ├── test_content_generator.py  # AI 생성 → 초안 업로드 → 정리 E2E
│   └── publish_first_post.py      # 사전 작성 원고를 초안으로 발행
├── src/
│   ├── content_generator.py       # OpenAI 기반 콘텐츠 생성기
│   └── wp_client.py               # WordPress REST API 클라이언트
├── .env.example                   # 환경 변수 예시
└── requirements.txt
```

## 🚀 설치 및 실행

### 1) 사전 준비

- Python 3.9+
- WordPress 사이트 (REST API 활성화, [Rank Math](https://rankmath.com/) 설치 권장)
- WordPress **Application Password** ([사용자 → 프로필 → 애플리케이션 비밀번호]에서 발급)
- OpenAI API Key

> ⚠️ Rank Math 메타(`rank_math_*`)를 REST API로 저장하려면 사이트 측에서 해당 meta 키가 REST에 노출(등록)되어 있어야 합니다. 반영되지 않는 경우 Rank Math 패널에서 값을 직접 확인하세요.

### 2) 설치

```bash
git clone <repository-url>
cd wp-blog-ai-agent

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3) 환경 변수 설정

```bash
cp .env.example .env
```

```dotenv
WP_SITE_URL=https://your-wordpress-site.com
WP_USERNAME=user
WP_APP_PASSWORD=xxxx xxxx xxxx xxxx xxxx xxxx
OPENAI_API_KEY=your-openai-api-key-here
```

`.env`는 `.gitignore`로 제외되어 있으니 키를 커밋하지 마세요.

### 4) 실행

스크립트는 **프로젝트 루트에서** 실행합니다(상대 경로 `config/`, `data/`, `.env` 사용).

```bash
# ① WordPress 연결·인증 확인
python scripts/test_wp_api.py

# ② AI 생성 → 초안 업로드 → 임시 글 삭제 (OpenAI 키 필요)
python scripts/test_content_generator.py

# ③ 사전 작성 원고를 초안으로 발행 (OpenAI 키 불필요)
python scripts/publish_first_post.py
```

> `test_wp_api.py`, `publish_first_post.py` 등 일부 스크립트에는 작성자의 사이트 URL/사용자명이 하드코딩되어 있습니다. 본인 환경에서 실행하기 전에 확인·수정하세요. `test_content_generator.py`는 업로드 후 임시 글을 **영구 삭제**하므로 주의하세요.

### 5) 코드에서 직접 사용

```python
from src.content_generator import ContentGenerator
from src.wp_client import WordPressClient

gen = ContentGenerator()  # config/config.yaml 로드, OPENAI_API_KEY 필요
post = gen.generate_post(
    title="숨은 정부 지원금 조회 방법",
    keyword="숨은 정부 지원금 조회",
    reference_dir="adsense_strategies",
    template_name="informational",
)

wp = WordPressClient()  # WP_* 환경 변수 필요
wp.create_post(
    title=post["seo_title"],
    content=post["content"],
    status="draft",
    seo_title=post["seo_title"],
    seo_description=post["seo_description"],
    seo_keywords=post["seo_keywords"],
)
```

> 클래스는 `.env`를 자동 로드하지 않으므로, 환경 변수를 직접 export 하거나 스크립트처럼 `.env`를 먼저 읽어 주세요.

## ⚙️ 설정 (`config/config.yaml`)

| 키 | 기본값 | 설명 |
| --- | --- | --- |
| `ai.openai.model` | `gpt-4o` | 사용할 OpenAI 모델 |
| `ai.openai.temperature` | `0.7` | 생성 다양성 |
| `ai.openai.max_tokens` | `3000` | 최대 출력 토큰 |
| `blog.default_status` | `draft` | 기본 발행 상태 |
| `blog.default_category_id` | `1` | 기본 카테고리 ID |

`ai.anthropic`, `seo.add_toc`, `seo.add_faq` 등 일부 항목은 설정만 정의되어 있고 아직 코드에 연결되지 않았습니다.

## 🔐 설계 시 고려한 점

- **초안 우선 발행**: 모든 예제가 `status="draft"`로 업로드해 사람이 검수한 뒤 공개하도록 설계했습니다.
- **JSON 모드 응답**: `response_format={"type": "json_object"}`로 파싱 실패를 줄이고, 실패 시 `None`을 반환해 호출부에서 안전하게 분기합니다.
- **인증 정보 분리**: 자격 증명은 환경 변수/`.env`로만 주입하며 저장소에 포함하지 않습니다.
- **프롬프트 규칙의 외부화**: 글 골격과 참고 자료를 파일로 분리해 코드 수정 없이 니치·톤을 교체할 수 있습니다.

## 🗺️ 로드맵

- [ ] Anthropic(Claude) 프로바이더 연결 (`ai.default_provider` 분기)
- [ ] 목차(TOC)·FAQ 자동 삽입 옵션 (`seo.*`) 적용
- [ ] 대표 이미지 생성/업로드 및 `max_images_per_post` 반영
- [ ] `schedule` 기반 주기 발행 및 키워드 큐 관리
- [ ] 생성 글의 Rank Math 체크리스트 사전 검증(글자 수·키워드 밀도)
- [ ] 단위 테스트 및 `python-dotenv` 기반 환경 로딩 통일

## ⚠️ 유의사항

- 생성된 글의 **사실 관계(수치·날짜·정책)는 반드시 공식 자료로 검수**한 뒤 공개하세요.
- 광고 클릭 유도 등 **구글 애드센스 정책** 위반 표현을 피하세요.
- OpenAI API 사용량에 따라 비용이 발생합니다.
