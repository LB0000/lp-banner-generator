"""
Text generation AI wrapper for concept generation and copy validation
Uses Google Gemini 2.0 Flash with new google-genai SDK
"""

import json
import logging
from typing import List, Optional
from google import genai
from google.genai import types

from .schema import LPData, Concept, DEFAULT_TEXT_LIMITS
from .utils import get_required_env

logger = logging.getLogger(__name__)


class TextAI:
    """Handles text generation and validation using Google Gemini"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-pro"):
        """
        Initialize TextAI

        Args:
            api_key: Google API key (if None, loads from env)
            model: Gemini model to use (default: gemini-2.5-pro, most powerful stable model)
        """
        self.api_key = api_key or get_required_env("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = model

        # Configure safety settings to be less restrictive for creative content
        self.safety_settings = [
            types.SafetySetting(
                category="HARM_CATEGORY_HARASSMENT",
                threshold="BLOCK_ONLY_HIGH"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_HATE_SPEECH",
                threshold="BLOCK_ONLY_HIGH"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                threshold="BLOCK_ONLY_HIGH"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_DANGEROUS_CONTENT",
                threshold="BLOCK_ONLY_HIGH"
            ),
        ]

        logger.info(f"TextAI initialized with model: {self.model_name}")

    def generate_concepts(
        self,
        lp_data: LPData,
        num_candidates: int = 3,
        num_final: int = 1
    ) -> List[Concept]:
        """
        Generate banner concepts from LP data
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
        """Generate concept candidates using Gemini"""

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
   - angle: 訴求角度
   - target: ターゲット層
   - headline: 見出し（全角{DEFAULT_TEXT_LIMITS['headline']}文字以内）
   - subcopy: 補足コピー（全角{DEFAULT_TEXT_LIMITS['subcopy']}文字以内）
   - cta: CTAボタン文言（全角{DEFAULT_TEXT_LIMITS['cta']}文字以内）
   - design_hint: 背景デザインの方向性（重要：以下のガイドラインに従うこと）

# design_hint作成ガイドライン（必須）
以下を避け、プロフェッショナルなデザインを提案すること：
❌ 避けるべき要素:
- お金、紙幣、硬貨の画像
- Inter、Roboto、Arialフォント
- 紫のグラデーション
- 平坦な白背景
- 人物の顔写真（顔認識回避のため）
- テキスト、文字、UIエレメント（背景のみ）

✅ 推奨要素:
- 業界に合った色彩（Tech: 深い青+明るい青、E-commerce: ブランドカラー+緊急感の赤、Finance: ネイビー+信頼の緑）
- 抽象的な幾何学模様、グラデーション、テクスチャ
- レイヤー構造（深度のある背景）
- 高コントラストな配色

design_hintの例：
- 良い例: "Deep navy blue background with electric cyan gradient overlay, abstract geometric shapes floating, high contrast modern minimalist aesthetic, clean composition, tech-forward mood"
- 悪い例: "お金の画像、紫グラデーション" ← これは絶対にNG

# 出力形式
JSON形式で出力してください:
{{
  "concepts": [
    {{
      "angle": "...",
      "target": "...",
      "headline": "...",
      "subcopy": "...",
      "cta": "...",
      "design_hint": "..."
    }}
  ]
}}"""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    safety_settings=self.safety_settings
                )
            )

            result = json.loads(response.text)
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

        except Exception as e:
            logger.error(f"Error generating concepts: {e}")
            raise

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

        prompt = f"""以下のコンセプトを評価し、広告効果が高い上位{num_final}案を選んでください。

評価基準:
1. インパクト
2. 明確性
3. 差別化
4. CTAの強さ

# コンセプト案
{chr(10).join(concept_texts)}

# 出力形式
JSON形式: {{"selected": [案番号, ...]}}"""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    safety_settings=self.safety_settings
                )
            )

            result = json.loads(response.text)
            selected_ids = result.get("selected", [])

            # Get selected concepts
            selected = []
            for concept_id in selected_ids[:num_final]:
                for concept in concepts:
                    if concept.concept_id == concept_id:
                        selected.append(concept)
                        break

            # Fallback
            if not selected:
                selected = concepts[:num_final]

            # Re-assign IDs
            for i, concept in enumerate(selected, 1):
                concept.concept_id = i

            return selected

        except Exception as e:
            logger.error(f"Error evaluating concepts: {e}")
            return concepts[:num_final]

    def validate_and_fix_copy(self, text: str, field_type: str) -> str:
        """Validate and fix copy for errors"""
        max_chars = DEFAULT_TEXT_LIMITS.get(field_type, 50)

        prompt = f"""以下のテキストをチェック・修正してください。

チェック項目:
1. 誤字脱字、表記ゆれ
2. {max_chars}文字以内
3. 自然な日本語

テキスト: {text}

修正後のテキストのみを出力してください。"""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    safety_settings=self.safety_settings
                )
            )

            fixed_text = response.text.strip()

            # Simple truncation fallback
            if len(fixed_text) > max_chars:
                fixed_text = fixed_text[:max_chars]

            return fixed_text

        except Exception as e:
            logger.error(f"Error validating copy: {e}")
            return text[:max_chars]
