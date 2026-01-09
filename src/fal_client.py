"""
fal.ai client for background generation and editing
"""

import logging
import time
from typing import Optional, Dict, Any
import fal_client

from .utils import get_required_env

logger = logging.getLogger(__name__)


class FalClient:
    """Handles fal.ai API calls for image generation and editing"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize FalClient

        Args:
            api_key: fal.ai API key (if None, loads from env)
        """
        self.api_key = api_key or get_required_env("FAL_KEY")
        fal_client.api_key = self.api_key

    def generate_background(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        resolution: str = "2K",
        max_retries: int = 1
    ) -> str:
        """
        Generate background image using nano-banana-pro

        Args:
            prompt: Generation prompt (should specify "no text", "no UI elements")
            aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
            resolution: Resolution (1K, 2K, 4K)
            max_retries: Maximum number of retries on failure

        Returns:
            URL of generated image

        Raises:
            Exception: If generation fails after retries
        """
        logger.info(f"Generating background: aspect_ratio={aspect_ratio}, resolution={resolution}")
        logger.debug(f"Prompt: {prompt}")

        # Ensure prompt specifies no text
        if "text" not in prompt.lower() and "文字" not in prompt:
            prompt = f"{prompt}. No text, no UI elements, no buttons."

        arguments = {
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
            "num_images": 1,
            "output_format": "png",
        }

        return self._call_fal_with_retry(
            "fal-ai/nano-banana-pro",
            arguments,
            max_retries
        )

    def edit_background_vertical(
        self,
        image_url: str,
        prompt: str,
        aspect_ratio: str,
        resolution: str = "2K",
        max_retries: int = 1
    ) -> str:
        """
        Edit background image to vertical format using nano-banana-pro/edit

        Args:
            image_url: URL of source image (1:1)
            prompt: Edit prompt (expansion direction)
            aspect_ratio: Target aspect ratio (9:16 or 4:5)
            resolution: Resolution (1K, 2K, 4K)
            max_retries: Maximum number of retries on failure

        Returns:
            URL of edited image

        Raises:
            Exception: If editing fails after retries
        """
        logger.info(f"Editing background to {aspect_ratio}: {image_url}")
        logger.debug(f"Edit prompt: {prompt}")

        arguments = {
            "prompt": prompt,
            "image_urls": [image_url],
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
            "num_images": 1,
            "output_format": "png",
        }

        return self._call_fal_with_retry(
            "fal-ai/nano-banana-pro/edit",
            arguments,
            max_retries
        )

    def _call_fal_with_retry(
        self,
        model: str,
        arguments: Dict[str, Any],
        max_retries: int
    ) -> str:
        """
        Call fal.ai API with retry logic

        Args:
            model: Model endpoint
            arguments: Model arguments
            max_retries: Maximum retries

        Returns:
            URL of result image

        Raises:
            Exception: If all retries fail
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                logger.info(f"Calling fal.ai: {model} (attempt {attempt + 1}/{max_retries + 1})")

                # Submit request
                handler = fal_client.submit(model, arguments=arguments)
                request_id = handler.request_id

                logger.info(f"Request submitted: request_id={request_id}")

                # Wait for result
                result = handler.get()

                # Extract image URL
                if not result or "images" not in result or not result["images"]:
                    raise Exception("No images in result")

                image_url = result["images"][0]["url"]
                logger.info(f"Generation successful: {image_url}")

                return image_url

            except Exception as e:
                last_error = e
                logger.error(f"fal.ai call failed (attempt {attempt + 1}): {str(e)}")

                if attempt < max_retries:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"All retries exhausted for {model}")

        # All retries failed
        error_msg = f"fal.ai call failed after {max_retries + 1} attempts: {str(last_error)}"
        logger.error(error_msg)
        raise Exception(error_msg)

    def generate_backgrounds_batch(
        self,
        prompts: list[str],
        aspect_ratio: str = "1:1",
        resolution: str = "2K"
    ) -> list[str]:
        """
        Generate multiple backgrounds (sequential for now, could be parallelized)

        Args:
            prompts: List of generation prompts
            aspect_ratio: Aspect ratio
            resolution: Resolution

        Returns:
            List of image URLs
        """
        logger.info(f"Generating {len(prompts)} backgrounds")

        results = []
        for i, prompt in enumerate(prompts, 1):
            try:
                logger.info(f"Generating background {i}/{len(prompts)}")
                url = self.generate_background(prompt, aspect_ratio, resolution)
                results.append(url)
            except Exception as e:
                logger.error(f"Failed to generate background {i}: {e}")
                results.append(None)  # Placeholder for failed generation

        return results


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
        # Add explicit instruction to not include text
        prompt += ". Important: No text, no letters, no words, no UI elements, no buttons. Background image only."

    return prompt


def create_vertical_expansion_prompt(original_prompt: str, aspect_ratio: str) -> str:
    """
    Create prompt for vertical expansion

    Args:
        original_prompt: Original background generation prompt
        aspect_ratio: Target aspect ratio (9:16 or 4:5)

    Returns:
        Expansion prompt
    """
    if aspect_ratio == "9:16":
        direction = "Expand this image vertically to create a tall portrait format (9:16 aspect ratio). Extend the top and bottom naturally while maintaining the central composition. Keep the style and mood consistent."
    elif aspect_ratio == "4:5":
        direction = "Expand this image vertically to create a portrait format (4:5 aspect ratio). Extend the top and bottom naturally while maintaining the central composition. Keep the style and mood consistent."
    else:
        direction = f"Expand this image to {aspect_ratio} aspect ratio naturally."

    # Combine with original style
    prompt = f"{direction} Style: {original_prompt}"

    return prompt
