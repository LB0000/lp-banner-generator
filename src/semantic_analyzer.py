"""
Semantic analyzer for LP content using Gemini
Extracts LP summary, target persona, and competitive advantage from text analysis
"""

import logging
from typing import Dict, List, Optional
from google import genai
from google.genai import types

from .utils import get_required_env

logger = logging.getLogger(__name__)


class SemanticAnalyzer:
    """Analyzes LP content semantically using Gemini"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-pro"):
        """
        Initialize SemanticAnalyzer

        Args:
            api_key: Gemini API key (if None, loads from env)
            model: Gemini model to use
        """
        self.api_key = api_key or get_required_env("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        self.model = model

        logger.info(f"SemanticAnalyzer initialized with {self.model}")

    def analyze_lp_content(
        self,
        title: str,
        description: str,
        headings: List[str],
        body_text: str
    ) -> Dict:
        """
        Analyze LP content to extract semantic insights

        Args:
            title: LP title
            description: Meta description
            headings: List of headings (h1-h3)
            body_text: Body text content (first 2000 chars recommended)

        Returns:
            Dictionary with:
                - lp_summary: 1-2 sentence summary of LP purpose
                - target_persona: Specific target audience description
                - competitive_advantage: Key differentiator or unique value proposition
        """
        logger.info("Analyzing LP content semantically")

        prompt = f"""以下のランディングページ情報を分析し、3つの重要な要素を抽出してください：

# LP情報
- タイトル: {title}
- 説明: {description}
- 見出し: {', '.join(headings[:5])}
- 本文抜粋: {body_text[:500]}...

# 抽出項目

1. **lp_summary** (LP要約):
   - このLPの目的・提供価値を1-2文で簡潔に要約
   - 「誰に」「何を」「どんな価値を」提供するかを明確に
   - 例: "中小企業向けのクラウド会計ソフト。経理業務を80%自動化し、確定申告を簡単にする。"

2. **target_persona** (ターゲットペルソナ):
   - 最も訴求したいターゲット層を具体的に記述（30-50文字）
   - 年齢層、職業、課題、ニーズを含める
   - 例: "30-40代の個人事業主・フリーランス。確定申告に悩み、経理の手間を減らしたい人"
   - 例: "IT業界の決裁者。セキュリティとコスト削減を重視する企業の情報システム部門長"

3. **competitive_advantage** (競合優位性):
   - このサービス/製品の最大の差別化ポイント（20-40文字）
   - 「業界初」「最安値」「最速」「独自機能」など明確な優位性
   - 例: "AI自動仕訳で手入力不要、業界最速の確定申告書作成"
   - 例: "銀行レベルのセキュリティで月額980円、導入実績10,000社"

# 出力形式
以下のJSON形式で回答してください：

{{
  "lp_summary": "LP要約（1-2文）",
  "target_persona": "ターゲットペルソナ（30-50文字）",
  "competitive_advantage": "競合優位性（20-40文字）"
}}

重要: 各項目は必ず日本語で、指定文字数内で簡潔に記述すること。"""

        try:
            # Call Gemini API
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )

            # Parse response
            import json
            result = json.loads(response.text)

            # Validate and truncate if necessary
            if "lp_summary" in result and len(result["lp_summary"]) > 200:
                result["lp_summary"] = result["lp_summary"][:200]

            if "target_persona" in result and len(result["target_persona"]) > 100:
                result["target_persona"] = result["target_persona"][:100]

            if "competitive_advantage" in result and len(result["competitive_advantage"]) > 80:
                result["competitive_advantage"] = result["competitive_advantage"][:80]

            logger.info(f"Semantic analysis result: persona='{result.get('target_persona', '')}'")
            return result

        except Exception as e:
            logger.error(f"Semantic analysis failed: {e}")
            # Return default values
            return {
                "lp_summary": f"{title}に関するサービス",
                "target_persona": "一般ユーザー",
                "competitive_advantage": "高品質なサービス提供"
            }
