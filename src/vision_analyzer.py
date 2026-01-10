"""
Vision analyzer for LP screenshots using Gemini Vision
Extracts brand colors, design style, and industry from visual analysis
"""

import logging
from typing import Dict, List, Optional
from pathlib import Path
from google import genai
from google.genai import types
import PIL.Image

from .utils import get_required_env

logger = logging.getLogger(__name__)


class VisionAnalyzer:
    """Analyzes LP screenshots using Gemini Vision"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-pro"):
        """
        Initialize VisionAnalyzer

        Args:
            api_key: Gemini API key (if None, loads from env)
            model: Gemini Vision model to use
        """
        self.api_key = api_key or get_required_env("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        self.model = model

        logger.info(f"VisionAnalyzer initialized with {self.model}")

    def analyze_screenshot(self, screenshot_path: str) -> Dict:
        """
        Analyze LP screenshot to extract visual characteristics

        Args:
            screenshot_path: Path to screenshot image

        Returns:
            Dictionary with:
                - brand_colors: List of hex color codes (e.g., ["#FF6B6B", "#4ECDC4"])
                - design_style: String description (e.g., "modern minimalist", "vibrant e-commerce")
                - industry: Detected industry (e.g., "SaaS", "E-commerce", "Finance")
        """
        if not Path(screenshot_path).exists():
            raise FileNotFoundError(f"Screenshot not found: {screenshot_path}")

        logger.info(f"Analyzing screenshot: {screenshot_path}")

        prompt = """このランディングページのスクリーンショットを分析し、以下の情報を抽出してください：

1. **brand_colors**: ブランドの主要カラー（最大5色）
   - 最も目立つ色から順に、HEXカラーコード形式で記載（例: "#FF6B6B"）
   - 背景色、ヘッダー色、CTA色、アクセント色を優先的に抽出
   - 黒(#000000)・白(#FFFFFF)・グレーは、それが明確にブランドカラーとして使われている場合のみ含める

2. **design_style**: デザインスタイルの簡潔な説明（英語、1-3単語）
   - 例: "modern minimalist", "vibrant e-commerce", "corporate professional", "creative bold", "luxury elegant"
   - トーン: モダン/クラシック、ミニマル/リッチ、プロフェッショナル/カジュアル

3. **industry**: 業界カテゴリ（以下から選択、または推測）
   - "SaaS", "E-commerce", "Finance", "Healthcare", "Education", "Real Estate",
     "Food & Beverage", "Fashion", "Technology", "Consulting", "Creative", "Other"

# 出力形式
以下のJSON形式で回答してください：

{
  "brand_colors": ["#色1", "#色2", "#色3"],
  "design_style": "スタイル説明",
  "industry": "業界名"
}

重要: brand_colorsは必ず配列形式で、HEXカラーコードのみを含めること。"""

        try:
            # Load image
            image = PIL.Image.open(screenshot_path)

            # Call Gemini Vision API
            response = self.client.models.generate_content(
                model=self.model,
                contents=[prompt, image],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )

            # Parse response
            import json
            result = json.loads(response.text)

            # Validate and clean brand_colors
            brand_colors = result.get("brand_colors", [])
            if isinstance(brand_colors, list):
                # Filter out invalid hex codes and ensure # prefix
                valid_colors = []
                for color in brand_colors:
                    if isinstance(color, str):
                        color = color.strip()
                        if not color.startswith("#"):
                            color = "#" + color
                        # Basic validation: # + 6 hex chars
                        if len(color) == 7 and all(c in "0123456789ABCDEFabcdef" for c in color[1:]):
                            valid_colors.append(color.upper())
                result["brand_colors"] = valid_colors[:5]  # Max 5 colors
            else:
                result["brand_colors"] = []

            logger.info(f"Vision analysis result: {result}")
            return result

        except Exception as e:
            logger.error(f"Vision analysis failed: {e}")
            # Return default values
            return {
                "brand_colors": [],
                "design_style": "modern professional",
                "industry": "Other"
            }
