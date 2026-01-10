"""
Banner evaluator - scores banners using vision AI
Supports both OpenAI and Google Gemini Vision with new google-genai SDK
"""

import logging
import base64
from typing import Dict, Optional
from pathlib import Path
import PIL.Image

from .schema import BannerSpec
from .utils import get_required_env, get_optional_env

logger = logging.getLogger(__name__)


class BannerEvaluator:
    """Evaluates banner quality using vision AI"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        provider: Optional[str] = None
    ):
        """
        Initialize evaluator

        Args:
            api_key: API key (if None, loads from env)
            model: Vision model to use
            provider: "gemini" or "openai" (if None, auto-detects)
        """
        # Auto-detect provider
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
            raise ValueError(f"Unknown provider: {provider}")

        logger.info(f"BannerEvaluator initialized with provider: {self.provider}, model: {self.model}")

    def _init_gemini(self, api_key: Optional[str], model: Optional[str]):
        """Initialize Gemini Vision client with new SDK"""
        try:
            from google import genai
        except ImportError:
            raise ImportError("google-genai not installed")

        self.api_key = api_key or get_required_env("GEMINI_API_KEY")
        self.model = model or "gemini-2.5-flash"

        self.client = genai.Client(api_key=self.api_key)

    def _init_openai(self, api_key: Optional[str], model: Optional[str]):
        """Initialize OpenAI Vision client"""
        from openai import OpenAI

        self.api_key = api_key or get_required_env("OPENAI_API_KEY")
        self.model = model or "gpt-4o"
        self.client = OpenAI(api_key=self.api_key)

    def evaluate(self, spec: BannerSpec, image_path: Path) -> Dict[str, int]:
        """
        Evaluate banner and return scores

        Args:
            spec: BannerSpec of the banner
            image_path: Path to banner image

        Returns:
            Dictionary with click_score, visual_score, message_score (1-10 each)
        """
        logger.info(f"Evaluating banner: {image_path.name}")

        if not image_path.exists():
            raise FileNotFoundError(f"Banner image not found: {image_path}")

        prompt = self._create_evaluation_prompt(spec)

        try:
            if self.provider == "gemini":
                # Load image for Gemini with new SDK
                image = PIL.Image.open(image_path)
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=[prompt, image]
                )
                scores = self._parse_scores(response.text)
            else:  # openai
                # Encode image to base64
                image_data = self._encode_image(image_path)
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "あなたは広告バナーの効果を評価する専門家です。3つの指標で10点満点で採点してください。"
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": prompt
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{image_data}"
                                    }
                                }
                            ]
                        }
                    ],
                    temperature=0.3,
                    max_tokens=500
                )
                scores = self._parse_scores(response.choices[0].message.content)

            logger.info(f"Evaluation scores: {scores}")
            return scores

        except Exception as e:
            logger.error(f"Error evaluating banner: {e}")
            return {
                "click_score": 5,
                "visual_score": 5,
                "message_score": 5
            }

    def _encode_image(self, image_path: Path) -> str:
        """Encode image to base64"""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def _create_evaluation_prompt(self, spec: BannerSpec) -> str:
        """Create evaluation prompt"""

        prompt = f"""この広告バナーを以下の3つの指標で評価してください（各10点満点）。

# バナー情報
- 見出し: {spec.headline}
- 補足: {spec.subcopy}
- CTA: {spec.cta}
- サイズ: {spec.width}×{spec.height}

# 評価指標

1. click_score（クリック誘導力）
   - 思わずクリックしたくなるか
   - CTAボタンが目立つか
   - 行動を促す力があるか
   配点: 1〜10点

2. visual_score（視覚的インパクト）
   - 目を引くデザインか
   - 色使いや構成が効果的か
   - 文字が読みやすいか
   配点: 1〜10点

3. message_score（メッセージ伝達力）
   - 何を訴求しているか明確か
   - ベネフィットが伝わるか
   - ターゲットに響くメッセージか
   配点: 1〜10点

# 出力形式
以下の形式で回答してください:

click_score: X点
visual_score: X点
message_score: X点

各スコアは1〜10の整数で回答してください。"""

        return prompt

    def _parse_scores(self, response_text: str) -> Dict[str, int]:
        """Parse scores from AI response"""

        scores = {
            "click_score": 5,
            "visual_score": 5,
            "message_score": 5
        }

        try:
            lines = response_text.strip().split("\n")

            for line in lines:
                line = line.strip()

                if "click_score" in line.lower():
                    score = self._extract_number(line)
                    if score is not None:
                        scores["click_score"] = score

                elif "visual_score" in line.lower():
                    score = self._extract_number(line)
                    if score is not None:
                        scores["visual_score"] = score

                elif "message_score" in line.lower():
                    score = self._extract_number(line)
                    if score is not None:
                        scores["message_score"] = score

        except Exception as e:
            logger.error(f"Error parsing scores: {e}")

        # Ensure scores are in valid range
        for key in scores:
            scores[key] = max(1, min(10, scores[key]))

        return scores

    def _extract_number(self, text: str) -> Optional[int]:
        """Extract number from text"""
        import re

        match = re.search(r'(\d+)', text)
        if match:
            return int(match.group(1))

        return None

    def evaluate_batch(self, specs_and_paths: list[tuple[BannerSpec, Path]]) -> list[Dict[str, int]]:
        """
        Evaluate multiple banners

        Args:
            specs_and_paths: List of (spec, image_path) tuples

        Returns:
            List of score dictionaries
        """
        logger.info(f"Evaluating {len(specs_and_paths)} banners")

        results = []

        for i, (spec, image_path) in enumerate(specs_and_paths, 1):
            logger.info(f"Evaluating banner {i}/{len(specs_and_paths)}")

            try:
                scores = self.evaluate(spec, image_path)
                results.append(scores)
            except Exception as e:
                logger.error(f"Failed to evaluate banner {i}: {e}")
                results.append({
                    "click_score": 5,
                    "visual_score": 5,
                    "message_score": 5
                })

        return results


def evaluate_banner(spec: BannerSpec, image_path: Path) -> Dict[str, int]:
    """
    Convenience function to evaluate a banner

    Args:
        spec: BannerSpec
        image_path: Path to banner image

    Returns:
        Scores dictionary
    """
    evaluator = BannerEvaluator()
    return evaluator.evaluate(spec, image_path)
