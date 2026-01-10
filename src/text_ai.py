"""
Text generation AI wrapper for concept generation and copy validation
Supports both OpenAI and Google Gemini
"""

import json
import logging
from typing import List, Dict, Optional
import os

from .schema import LPData, Concept, DEFAULT_TEXT_LIMITS
from .utils import get_required_env, get_optional_env

logger = logging.getLogger(__name__)


class TextAI:
    """Handles text generation and validation using OpenAI or Gemini"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        provider: Optional[str] = None
    ):
        """
        Initialize TextAI

        Args:
            api_key: API key (if None, loads from env)
            model: Model name (if None, uses default for provider)
            provider: "gemini" or "openai" (if None, auto-detects from env)
        """
        # Auto-detect provider if not specified
        if provider is None:
            if get_optional_env("GEMINI_API_KEY"):
                provider = "gemini"
            elif get_optional_env("OPENAI_API_KEY"):
                provider = "openai"
            else:
                raise ValueError("No API key found. Set GEMINI_API_KEY or OPENAI_API_KEY")

        self.provider = provider.lower()

        if self.provider == "gemini":
            self._init_gemini(api_key, model)
        elif self.provider == "openai":
            self._init_openai(api_key, model)
        else:
            raise ValueError(f"Unknown provider: {provider}. Use 'gemini' or 'openai'")

        logger.info(f"TextAI initialized with provider: {self.provider}, model: {self.model}")

    def _init_gemini(self, api_key: Optional[str], model: Optional[str]):
        """Initialize Gemini client"""
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError("google-generativeai not installed. Run: pip install google-generativeai")

        self.api_key = api_key or get_required_env("GEMINI_API_KEY")
        self.model = model or "gemini-2.0-flash-exp"

        genai.configure(api_key=self.api_key)
        self.client = genai.GenerativeModel(
            self.model,
            generation_config={
                "temperature": 0.8,
                "response_mime_type": "application/json"
            }
        )

    def _init_openai(self, api_key: Optional[str], model: Optional[str]):
        """Initialize OpenAI client"""
        from openai import OpenAI

        self.api_key = api_key or get_required_env("OPENAI_API_KEY")
        self.model = model or "gpt-4o"
        self.client = OpenAI(api_key=self.api_key)

    def generate_concepts(
        self,
        lp_data: LPData,
        num_candidates: int = 6,
        num_final: int = 2
    ) -> List[Concept]:
        """
        Generate banner concepts from LP data

        Args:
            lp_data: Extracted LP data
            num_candidates: Number of candidates to generate
            num_final: Number of final concepts to return

        Returns:
            List of final Concept objects
        """
        logger.info(f"Generating {num_candidates} concept candidates")

        # Generate candidates
        candidates = self._generate_concept_candidates(lp_data, num_candidates)

        if not candidates:
            raise Exception("Failed to generate concept candidates")

        logger.info(f"Generated {len(candidates)} candidates")

        # Evaluate and select top concepts
        final_concepts = self._evaluate_and_select(candidates, num_final)

        # Validate and fix copy for final concepts
        for concept in final_concepts:
            concept.headline = self.validate_and_fix_copy(concept.headline, "headline")
            concept.subcopy = self.validate_and_fix_copy(concept.subcopy, "subcopy")
            concept.cta = self.validate_and_fix_copy(concept.cta, "cta")

        logger.info(f"Selected {len(final_concepts)} final concepts")
        return final_concepts

    def _generate_concept_candidates(self, lp_data: LPData, num: int) -> List[Concept]:
        """Generate concept candidates using AI"""

        prompt = f"""あなたは広告バナーのコピーライターです。以下のLP情報から、{num}個の広告バナーのコンセプトを生成してください。

# LP情報
- タイトル: {lp_data.title}
- 説明: {lp_data.description}
- 見出し: {', '.join(lp_data.headings[:5])}
- CTAの例: {', '.join(lp_data.cta_candidates[:3])}
- キーワード: {', '.join(lp_data.keywords[:5])}

# 要件
1. ターゲット層と訴求角度が異なる{num}案を作成
2. 各案に以下を含める:
   - angle: 訴求角度（例: 課題解決型、実績訴求型、期間限定型など）
   - target: ターゲット層（例: 30代ビジネスパーソン、初心者など）
   - headline: 見出し（全角{DEFAULT_TEXT_LIMITS['headline']}文字以内、インパクト重視）
   - subcopy: 補足コピー（全角{DEFAULT_TEXT_LIMITS['subcopy']}文字以内、具体的なメリット）
   - cta: CTAボタン文言（全角{DEFAULT_TEXT_LIMITS['cta']}文字以内、行動を促す）
   - design_hint: 背景デザインの方向性（文字を含めず、雰囲気や色味、写真の内容のみ記述）

# 出力形式
必ずJSON形式で出力してください。以下の形式に従ってください:

{{
  "concepts": [
    {{
      "angle": "訴求角度",
      "target": "ターゲット層",
      "headline": "見出し文",
      "subcopy": "補足コピー文",
      "cta": "CTA文言",
      "design_hint": "背景デザインの方向性（文字なし）"
    }},
    ...
  ]
}}

JSONのみを出力し、説明文は不要です。"""

        try:
            if self.provider == "gemini":
                response = self.client.generate_content(prompt)
                result = json.loads(response.text)
            else:  # openai
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "あなたは優秀な広告コピーライターです。指示に従ってJSON形式で出力してください。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.8,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)

            concepts = []
            for i, concept_data in enumerate(result.get("concepts", [])[:num], 1):
                concepts.append(Concept(
                    concept_id=i,
                    angle=concept_data.get("angle", ""),
                    target=concept_data.get("target", ""),
                    headline=concept_data.get("headline", ""),
                    subcopy=concept_data.get("subcopy", ""),
                    cta=concept_data.get("cta", ""),
                    design_hint=concept_data.get("design_hint", "")
                ))

            return concepts

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return self._retry_json_generation(lp_data, num)

        except Exception as e:
            logger.error(f"Error generating concepts: {e}")
            raise

    def _retry_json_generation(self, lp_data: LPData, num: int) -> List[Concept]:
        """Retry concept generation with stricter JSON instruction"""
        logger.info("Retrying concept generation with strict JSON mode")

        prompt = f"""以下のLP情報から{num}個の広告バナーコンセプトを生成し、有効なJSONのみを出力してください。

LP情報: {lp_data.title}, {lp_data.description}

出力形式（この形式を厳守）:
{{"concepts": [{{"angle": "文字列", "target": "文字列", "headline": "文字列", "subcopy": "文字列", "cta": "文字列", "design_hint": "文字列"}}]}}"""

        try:
            if self.provider == "gemini":
                response = self.client.generate_content(prompt)
                result = json.loads(response.text)
            else:  # openai
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "有効なJSONのみを出力してください。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)

            concepts = []
            for i, concept_data in enumerate(result.get("concepts", [])[:num], 1):
                concepts.append(Concept(
                    concept_id=i,
                    angle=concept_data.get("angle", "訴求"),
                    target=concept_data.get("target", "ターゲット"),
                    headline=concept_data.get("headline", "見出し"),
                    subcopy=concept_data.get("subcopy", "補足"),
                    cta=concept_data.get("cta", "詳しくはこちら"),
                    design_hint=concept_data.get("design_hint", "シンプルな背景")
                ))

            return concepts

        except Exception as e:
            logger.error(f"Retry failed: {e}")
            raise Exception("Failed to generate concepts after retry")

    def _evaluate_and_select(self, concepts: List[Concept], num_final: int) -> List[Concept]:
        """Evaluate concepts and select top ones"""

        logger.info(f"Evaluating {len(concepts)} concepts")

        concept_texts = []
        for concept in concepts:
            concept_texts.append(
                f"【案{concept.concept_id}】\n"
                f"訴求角度: {concept.angle}\n"
                f"ターゲット: {concept.target}\n"
                f"見出し: {concept.headline}\n"
                f"補足: {concept.subcopy}\n"
                f"CTA: {concept.cta}"
            )

        prompt = f"""以下の{len(concepts)}個の広告バナーコンセプトを評価し、広告効果が高いと思われる上位{num_final}案を選んでください。

評価基準:
1. インパクト: 見出しが目を引くか
2. 明確性: メリットが明確に伝わるか
3. 差別化: 他案と比べて独自性があるか
4. CTAの強さ: 行動を促す力があるか

# コンセプト案
{chr(10).join(concept_texts)}

# 出力形式
上位{num_final}案の番号を配列で返してください。例: {{"selected": [3, 1]}}

JSONのみを出力してください。"""

        try:
            if self.provider == "gemini":
                response = self.client.generate_content(prompt)
                result = json.loads(response.text)
            else:  # openai
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "あなたは広告効果を評価する専門家です。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)

            selected_ids = result.get("selected", [])

            selected = []
            for concept_id in selected_ids[:num_final]:
                for concept in concepts:
                    if concept.concept_id == concept_id:
                        selected.append(concept)
                        break

            if len(selected) < num_final:
                logger.warning(f"Selection incomplete, using first {num_final} concepts")
                selected = concepts[:num_final]

            for i, concept in enumerate(selected, 1):
                concept.concept_id = i

            return selected

        except Exception as e:
            logger.error(f"Error evaluating concepts: {e}")
            return concepts[:num_final]

    def validate_and_fix_copy(self, text: str, field_type: str) -> str:
        """
        Validate and fix copy for errors

        Args:
            text: Text to validate
            field_type: Type of text (headline, subcopy, cta)

        Returns:
            Fixed text
        """
        max_chars = DEFAULT_TEXT_LIMITS.get(field_type, 50)

        if len(text) > max_chars:
            logger.info(f"Text exceeds limit ({len(text)} > {max_chars}), shortening")
            text = self._shorten_text(text, max_chars, field_type)

        prompt = f"""以下の{field_type}テキストをチェックし、問題があれば修正してください。

チェック項目:
1. 誤字脱字
2. 表記ゆれ（例: 「出来る」→「できる」、数字の全角/半角統一）
3. 句読点の位置（文末の句点は不要）
4. 括弧の対応（開き括弧と閉じ括弧）
5. 不自然な改行や空白

テキスト: {text}

修正後のテキストのみを出力してください。説明は不要です。"""

        try:
            if self.provider == "gemini":
                response = self.client.generate_content(prompt)
                fixed_text = response.text.strip()
            else:  # openai
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "あなたは校正の専門家です。指示に従って修正後のテキストのみを出力してください。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=200
                )
                fixed_text = response.choices[0].message.content.strip()

            fixed_text = fixed_text.strip('"\'')

            if len(fixed_text) > max_chars:
                fixed_text = fixed_text[:max_chars]

            return fixed_text

        except Exception as e:
            logger.error(f"Error validating copy: {e}")
            return text[:max_chars]

    def _shorten_text(self, text: str, max_chars: int, field_type: str) -> str:
        """Shorten text using AI"""

        prompt = f"""以下の{field_type}テキストを{max_chars}文字以内に短縮してください。意味とインパクトを保ちながら、簡潔にしてください。

元のテキスト: {text}

短縮後のテキストのみを出力してください。"""

        try:
            if self.provider == "gemini":
                response = self.client.generate_content(prompt)
                shortened = response.text.strip()
            else:  # openai
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "テキストを短縮する専門家です。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=100
                )
                shortened = response.choices[0].message.content.strip()

            shortened = shortened.strip('"\'')

            if len(shortened) > max_chars:
                shortened = shortened[:max_chars]

            return shortened

        except Exception as e:
            logger.error(f"Error shortening text: {e}")
            return text[:max_chars]
