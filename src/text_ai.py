"""
Text generation AI wrapper for concept generation and copy validation
Uses Google Gemini 2.5 Pro with google-genai SDK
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

        prompt = f"""あなたはプロフェッショナルな広告バナーのコピーライター兼マーケティングストラテジストです。
LP情報を分析し、ターゲットオーディエンスに響く高品質な広告バナーコンセプトを{num}個生成してください。

# LP情報
- タイトル: {lp_data.title}
- 説明: {lp_data.description}
- 見出し: {', '.join(lp_data.headings[:5])}
- CTAの例: {', '.join(lp_data.cta_candidates[:3])}
- キーワード: {', '.join(lp_data.keywords[:5])}

# マーケティングフレームワーク（必須）
各コンセプトはAIDAモデルに従うこと：
1. **Attention（注目）**: headlineで強烈な第一印象を与える
2. **Interest（興味）**: subcopyで具体的なベネフィットを提示
3. **Desire（欲求）**: ターゲットの悩みを解決する未来を見せる
4. **Action（行動）**: ctaで明確な次のアクションを促す

# コンセプト作成要件
各案に以下を含め、{num}案は**異なるターゲット層と訴求角度**であること：

1. **angle（訴求角度）**: 
   - USP（独自の強み）を明確に
   - 例: "時間短縮", "コスト削減", "専門性", "限定性", "社会的証明"

2. **target（ターゲット層）**: 
   - 具体的なペルソナ設定
   - 例: "30代のキャリア志向女性", "IT業界の決裁者", "副業を始めたい会社員"

3. **headline（見出し）**: 全角{DEFAULT_TEXT_LIMITS['headline']}文字以内
   - ベネフィットを数字で具体化（例: "3日で", "80%削減"）
   - 問いかけ形式で共感を誘う（例: "〜で悩んでいませんか？"）
   - 強い動詞を使う（"実現", "達成", "解決", "獲得"）

4. **subcopy（補足コピー）**: 全角{DEFAULT_TEXT_LIMITS['subcopy']}文字以内
   - headlineを補強する具体的な証拠
   - 社会的証明（実績、利用者数）や限定性

5. **cta（CTAボタン文言）**: 全角{DEFAULT_TEXT_LIMITS['cta']}文字以内
   - 行動を促す動詞で開始（"今すぐ", "無料で"）
   - 価値を明示（"無料相談", "資料請求", "限定特典"）
   - 緊急性を演出（"期間限定", "今だけ"）

6. **design_hint（背景デザイン指示）**: 英語で記述、以下のガイドラインに従うこと

# design_hint作成ガイドライン（デザイン原則）

## ❌ 絶対に避けるべき要素
- お金、紙幣、硬貨、現金の画像
- 文字、テキスト、UI要素、ボタン（背景のみ生成）
- Inter、Roboto、Arialフォント（AIのデフォルト）
- 紫のグラデーション（汎用的すぎる）
- 平坦な白背景（深度がない）

## ✅ 推奨デザイン要素

### カラー戦略（色彩心理学）
業界別の推奨カラーパレット：
- **Tech/SaaS**: Deep navy (#0F172A) + Electric cyan (#00D9FF) → 革新性、信頼性
- **E-commerce**: Brand primary + Urgency red (#EF4444) → 購買意欲、緊急性
- **Finance**: Navy blue (#1E3A8A) + Trust green (#10B981) → 安定性、成長
- **Health/Wellness**: Forest green (#1D4E2A) + Soft yellow (#FCD34D) → 健康、活力
- **Luxury**: Deep burgundy (#5C0A0A) + Gold (#FFD700) → 高級感、特別感
- **Creative**: Bold magenta (#D946EF) + Vibrant orange (#FF6B35) → 創造性、エネルギー

### 視覚階層（Visual Hierarchy）
- **レイヤー構造**: 3層以上の深度（foreground, midground, background）
- **グラデーション**: 最低2色、理想は3-4色のグラデーション
- **コントラスト**: 明暗差を明確に（背景が暗い→テキスト用に明るい領域を確保）

### デザインパターン
- 抽象的幾何学模様（三角形、六角形、流線形）
- テクスチャとノイズ（微細なグレイン、ホログラフィック効果）
- ライティングエフェクト（グロー、リムライト、アンビエントオクルージョン）
- モーションブラー（動きの示唆）

## design_hint記述例（Few-shot Learning）

### 良い例：
```
"Deep navy blue (#0F172A) background with diagonal electric cyan (#00D9FF) gradient from top-right to bottom-left, 
overlaid with floating abstract hexagonal shapes in semi-transparent white, 
subtle grain texture for depth, high contrast composition with bright top-left corner fading to dark bottom-right, 
modern tech aesthetic, clean and minimalist, professional corporate style"
```

### 悪い例（絶対にNG）：
```
"お金の画像、紫のグラデーション、白背景"  ← 具体性がなく、禁止要素を含む
"人物の写真とテキスト"  ← 顔写真とテキストは禁止
```

### 業界別の具体例：

**SaaS/Tech系**:
```
"Dark slate background (#1E293B) with vibrant blue-to-cyan gradient overlay, 
geometric grid pattern with glowing nodes, futuristic HUD elements (non-text), 
high-tech atmosphere with lens flares and light rays, modern minimalist composition"
```

**E-commerce系**:
```
"Warm gradient from coral pink (#FF6B6B) to sunset orange (#FFA500), 
abstract product silhouettes in semi-transparent layers, 
energetic diagonal composition, bright and inviting mood, 
shopping-themed abstract shapes (bags, stars) without text"
```

**Finance系**:
```
"Professional navy blue (#1A365D) to deep teal (#115E59) gradient, 
subtle graph line patterns (abstract, no numbers), 
gold accent highlights (#D4AF37) in top-right corner, 
trustworthy and stable composition, clean corporate aesthetic"
```

# 出力形式
以下のJSON形式で、マーケティング戦略とデザイン原則に基づいた{num}個のコンセプトを出力してください：

{{
  "concepts": [
    {{
      "angle": "訴求角度（USPを明確に）",
      "target": "ターゲット層（具体的なペルソナ）",
      "headline": "ベネフィット重視の見出し（{DEFAULT_TEXT_LIMITS['headline']}文字以内）",
      "subcopy": "証拠と社会的証明（{DEFAULT_TEXT_LIMITS['subcopy']}文字以内）",
      "cta": "行動を促すCTA（{DEFAULT_TEXT_LIMITS['cta']}文字以内）",
      "design_hint": "英語での詳細なデザイン指示（業界別カラーパレット、3層構造、高コントラスト）"
    }}
  ]
}}

重要: design_hintは必ず英語で、上記の「良い例」のように具体的な色コード、レイヤー構造、視覚効果を含めて記述すること。"""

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
