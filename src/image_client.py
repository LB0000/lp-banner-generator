"""
Gemini image generation client (Nano Banana / Nano Banana Pro)
"""

import logging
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
        try:
            # TEMPORARY: Gemini image generation API is not yet stable
            # Use placeholder image for now
            logger.warning("Using placeholder image - Gemini image generation API not yet supported")

            # Create a simple colored placeholder
            temp_path = self._create_placeholder_image(prompt, aspect_ratio)
            logger.info(f"Placeholder image created: {temp_path}")
            return temp_path

        except Exception as e:
            logger.error(f"Placeholder image generation failed: {str(e)}")
            raise Exception(f"Image generation failed: {str(e)}")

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

    def _create_placeholder_image(self, prompt: str, aspect_ratio: str) -> str:
        """Create a colored placeholder image"""
        from PIL import Image, ImageDraw
        import tempfile
        from pathlib import Path
        import uuid
        import hashlib

        # Determine dimensions based on aspect ratio
        aspect_map = {
            "1:1": (1080, 1080),
            "9:16": (1080, 1920),
            "4:5": (1080, 1350)
        }
        width, height = aspect_map.get(aspect_ratio, (1080, 1080))

        # Generate color from prompt hash
        hash_value = int(hashlib.md5(prompt.encode()).hexdigest()[:6], 16)
        r = (hash_value >> 16) & 0xFF
        g = (hash_value >> 8) & 0xFF
        b = hash_value & 0xFF

        # Create gradient background
        image = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(image)

        # Draw gradient
        for y in range(height):
            ratio = y / height
            current_r = int(r * (1 - ratio * 0.3))
            current_g = int(g * (1 - ratio * 0.3))
            current_b = int(b * (1 - ratio * 0.3))
            draw.line([(0, y), (width, y)], fill=(current_r, current_g, current_b))

        # Save to temp file
        temp_dir = Path(tempfile.gettempdir()) / "lp_banner_bg"
        temp_dir.mkdir(exist_ok=True)
        temp_file = temp_dir / f"{uuid.uuid4()}.png"
        image.save(temp_file, 'PNG')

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
