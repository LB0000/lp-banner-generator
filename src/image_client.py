"""
Gemini image generation client (Nano Banana / Nano Banana Pro)
"""

import logging
import time
from typing import Optional
import google.generativeai as genai

from .utils import get_required_env

logger = logging.getLogger(__name__)


class ImageClient:
    """Handles Gemini API calls for image generation (Nano Banana models)"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ImageClient

        Args:
            api_key: Gemini API key (if None, loads from env)
        """
        self.api_key = api_key or get_required_env("GEMINI_API_KEY")
        genai.configure(api_key=self.api_key)

        # Use Nano Banana Pro for better quality
        self.model = genai.GenerativeModel("gemini-2.0-flash-exp")

        logger.info("ImageClient initialized with Gemini Nano Banana")

    def generate_background(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        max_retries: int = 1
    ) -> str:
        """
        Generate background image using Gemini (Nano Banana)

        Args:
            prompt: Generation prompt (should specify "no text", "no UI elements")
            aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
            max_retries: Maximum number of retries on failure

        Returns:
            URL or base64 data of generated image

        Raises:
            Exception: If generation fails after retries
        """
        logger.info(f"Generating background with Gemini: aspect_ratio={aspect_ratio}")
        logger.debug(f"Prompt: {prompt}")

        # Ensure prompt specifies no text
        if "text" not in prompt.lower() and "文字" not in prompt:
            prompt = f"{prompt}. No text, no UI elements, no buttons, background only."

        # Map aspect ratio to Gemini format
        aspect_ratio_map = {
            "1:1": "1:1",
            "9:16": "9:16",
            "4:5": "4:5"
        }

        gemini_aspect = aspect_ratio_map.get(aspect_ratio, "1:1")

        return self._generate_with_retry(prompt, gemini_aspect, max_retries)

    def edit_background_vertical(
        self,
        image_path: str,
        prompt: str,
        aspect_ratio: str,
        max_retries: int = 1
    ) -> str:
        """
        Edit background image to vertical format using Gemini

        Note: Gemini doesn't have direct image editing, so we regenerate
        with the same style description but different aspect ratio

        Args:
            image_path: Path to source image (used for reference)
            prompt: Generation prompt with style description
            aspect_ratio: Target aspect ratio (9:16 or 4:5)
            max_retries: Maximum number of retries on failure

        Returns:
            URL or base64 data of generated vertical image
        """
        logger.info(f"Generating vertical background with Gemini: {aspect_ratio}")

        # Since Gemini doesn't have image editing, regenerate with vertical aspect
        vertical_prompt = f"{prompt}. Vertical composition optimized for {aspect_ratio} aspect ratio."

        return self.generate_background(vertical_prompt, aspect_ratio, max_retries)

    def _generate_with_retry(
        self,
        prompt: str,
        aspect_ratio: str,
        max_retries: int
    ) -> str:
        """
        Generate image with retry logic

        Args:
            prompt: Generation prompt
            aspect_ratio: Aspect ratio
            max_retries: Maximum retries

        Returns:
            Image data (URL or base64)
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                logger.info(f"Generating image (attempt {attempt + 1}/{max_retries + 1})")

                # Generate image using Gemini
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        response_modalities=["image"],
                        aspect_ratio=aspect_ratio
                    )
                )

                # Extract image data
                if response.parts:
                    for part in response.parts:
                        if hasattr(part, 'inline_data'):
                            # Return base64 data
                            import base64
                            image_data = part.inline_data.data
                            # Save to temp file and return path
                            temp_path = self._save_temp_image(image_data)
                            logger.info(f"Image generated successfully: {temp_path}")
                            return temp_path

                raise Exception("No image data in response")

            except Exception as e:
                last_error = e
                logger.error(f"Image generation failed (attempt {attempt + 1}): {str(e)}")

                if attempt < max_retries:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)

        error_msg = f"Image generation failed after {max_retries + 1} attempts: {str(last_error)}"
        logger.error(error_msg)
        raise Exception(error_msg)

    def _save_temp_image(self, image_data: bytes) -> str:
        """Save image data to temporary file and return path"""
        import tempfile
        from pathlib import Path

        # Create temp file
        temp_dir = Path(tempfile.gettempdir()) / "lp_banner_bg"
        temp_dir.mkdir(exist_ok=True)

        import uuid
        temp_file = temp_dir / f"{uuid.uuid4()}.png"

        # Write image data
        temp_file.write_bytes(image_data)

        return str(temp_file)

    def generate_backgrounds_batch(
        self,
        prompts: list[str],
        aspect_ratio: str = "1:1"
    ) -> list[str]:
        """
        Generate multiple backgrounds

        Args:
            prompts: List of generation prompts
            aspect_ratio: Aspect ratio

        Returns:
            List of image paths
        """
        logger.info(f"Generating {len(prompts)} backgrounds")

        results = []
        for i, prompt in enumerate(prompts, 1):
            try:
                logger.info(f"Generating background {i}/{len(prompts)}")
                path = self.generate_background(prompt, aspect_ratio)
                results.append(path)
            except Exception as e:
                logger.error(f"Failed to generate background {i}: {e}")
                results.append(None)

        return results


# Backward compatibility aliases
FalClient = ImageClient


def create_background_prompt(design_hint: str, ensure_no_text: bool = True) -> str:
    """
    Create background generation prompt from design hint

    Args:
        design_hint: Design direction from concept
        ensure_no_text: Whether to explicitly add "no text" instruction

    Returns:
        Complete background generation prompt
    """
    prompt = design_hint

    if ensure_no_text:
        prompt += ". Important: No text, no letters, no words, no UI elements, no buttons. Background image only."

    return prompt


def create_vertical_expansion_prompt(original_prompt: str, aspect_ratio: str) -> str:
    """
    Create prompt for vertical expansion

    Args:
        original_prompt: Original background generation prompt
        aspect_ratio: Target aspect ratio (9:16 or 4:5)

    Returns:
        Vertical generation prompt
    """
    if aspect_ratio == "9:16":
        direction = "Create a tall vertical composition (9:16 aspect ratio) with the same style and mood. Optimize composition for vertical format."
    elif aspect_ratio == "4:5":
        direction = "Create a portrait composition (4:5 aspect ratio) with the same style and mood. Optimize composition for portrait format."
    else:
        direction = f"Create a {aspect_ratio} composition with the same style and mood."

    # Combine with original style
    prompt = f"{direction} Style: {original_prompt}"

    return prompt
