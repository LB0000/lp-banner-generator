"""
Gemini image generation client (Nano Banana / Nano Banana Pro)
Uses the new google-genai SDK
"""

import logging
from typing import Optional
from pathlib import Path
import tempfile
import uuid
import random
from google import genai
from google.genai import types
import PIL.Image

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
        self.client = genai.Client(api_key=self.api_key)

        # Use Nano Banana Pro (gemini-3-pro-image-preview) for highest quality
        # Note: This is a preview model but offers superior image generation
        # Alternative: gemini-2.5-flash-image (stable but lower quality)
        self.model = "gemini-3-pro-image-preview"

        logger.info(f"ImageClient initialized with {self.model}")

    def generate_background(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        max_retries: int = 1
    ) -> str:
        """
        Generate background image using Gemini Nano Banana

        Args:
            prompt: Generation prompt (should specify "no text", "no UI elements")
            aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
            max_retries: Maximum number of retries on failure

        Returns:
            Path to generated image file

        Raises:
            Exception: If generation fails after retries
        """
        logger.info(f"Generating background with {self.model}: aspect_ratio={aspect_ratio}")
        logger.debug(f"Prompt: {prompt}")

        # Ensure prompt specifies no text
        if "text" not in prompt.lower() and "文字" not in prompt:
            prompt = f"{prompt}. No text, no letters, no words, no UI elements, no buttons. Background image only."

        return self._generate_with_retry(prompt, aspect_ratio, max_retries)

    def generate_banner(
        self,
        headline: str,
        subcopy: str,
        cta: str,
        design_hint: str,
        aspect_ratio: str = "1:1",
        max_retries: int = 1
    ) -> str:
        """
        Generate complete banner with text using Nano Banana Pro

        This method generates a complete advertising banner with text elements
        integrated into the design, rather than overlaying text on a background.

        Args:
            headline: Main headline text (Japanese OK)
            subcopy: Subcopy text (Japanese OK)
            cta: Call-to-action button text (Japanese OK)
            design_hint: Design direction in English (colors, layout, style)
            aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
            max_retries: Maximum number of retries on failure

        Returns:
            Path to generated banner image file

        Raises:
            Exception: If generation fails after retries
        """
        logger.info(f"Generating complete banner with {self.model}: aspect_ratio={aspect_ratio}")
        logger.info(f"Headline: {headline}")
        logger.info(f"Subcopy: {subcopy}")
        logger.info(f"CTA: {cta}")

        # Create comprehensive banner generation prompt
        prompt = f"""Create a professional advertising banner image with the following specifications:

TEXT CONTENT (CRITICAL - Display exactly as written):
1. Headline (large, prominent): {headline}
2. Subcopy (medium, supporting): {subcopy}
3. CTA Button (bold, action-oriented): {cta}

DESIGN DIRECTION:
{design_hint}

LAYOUT REQUIREMENTS:
- Visual hierarchy: Headline (top/center, largest) → Subcopy (middle, medium) → CTA Button (bottom, prominent)
- Text must be clearly readable with high contrast against background
- CTA button should have distinct background color (gradient recommended)
- Professional advertising banner aesthetic
- Text positioning optimized for {aspect_ratio} aspect ratio

TEXT RENDERING REQUIREMENTS:
- Render Japanese text EXACTLY as provided above
- Use professional sans-serif font (NOT Inter, NOT Roboto, NOT Arial)
- Noto Sans JP or similar high-quality Japanese font
- Text should be anti-aliased and pixel-perfect
- NO spelling mistakes or character corruption

QUALITY REQUIREMENTS:
- Professional commercial advertising quality
- High contrast and visual impact
- Text and background elements harmoniously integrated
- 2K resolution output
- No watermarks, no template artifacts

IMPORTANT: This is a complete banner design, not just a background. Include ALL text elements as specified above."""

        logger.info(f"Banner prompt length: {len(prompt)} chars")

        return self._generate_with_retry(prompt, aspect_ratio, max_retries)

    def generate_banner_from_reference(
        self,
        reference_image_path: str,
        headline: str,
        subcopy: str,
        cta: str,
        brand_colors: list[str],
        aspect_ratio: str = "1:1",
        max_retries: int = 1
    ) -> str:
        """
        Generate banner using reference image for layout

        Uses Gemini Vision to analyze reference image layout and replicate
        the design structure while replacing text content and applying brand colors.

        Args:
            reference_image_path: Path to reference banner image
            headline: Main headline text (Japanese OK)
            subcopy: Subcopy text (Japanese OK)
            cta: Call-to-action button text (Japanese OK)
            brand_colors: List of brand colors (hex codes like ["#FF6B6B", "#4ECDC4"])
            aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
            max_retries: Maximum number of retries on failure

        Returns:
            Path to generated banner image file

        Raises:
            Exception: If generation fails after retries
        """
        logger.info(f"Generating banner from reference: {reference_image_path}")
        logger.info(f"Headline: {headline}")
        logger.info(f"Subcopy: {subcopy}")
        logger.info(f"CTA: {cta}")
        logger.info(f"Brand colors: {brand_colors}")

        # Load reference image
        if not Path(reference_image_path).exists():
            raise FileNotFoundError(f"Reference image not found: {reference_image_path}")

        reference_image = PIL.Image.open(reference_image_path)

        # Create brand color palette string
        color_palette = ", ".join(brand_colors) if brand_colors else "modern professional colors"

        # Create prompt for reference-based generation
        prompt = f"""Analyze the layout, composition, and design structure of this reference advertising banner, then create a NEW professional advertising banner with the EXACT SAME layout structure but with DIFFERENT content.

CRITICAL - TEXT CONTENT TO USE (display exactly as written):
1. Headline (large, prominent): {headline}
2. Subcopy (medium, supporting): {subcopy}
3. CTA Button (bold, action-oriented): {cta}

LAYOUT REQUIREMENTS:
- Replicate the EXACT layout structure from the reference image
- Maintain the SAME visual hierarchy and text positioning
- Keep the SAME composition balance and spacing
- Preserve the SAME CTA button style and position

DESIGN CUSTOMIZATION:
- Apply brand color palette: {color_palette}
- Use brand colors for background, accents, and CTA button
- Create harmonious color scheme based on provided palette
- Maintain high contrast for text readability

TEXT RENDERING REQUIREMENTS:
- Render Japanese text EXACTLY as provided above
- Use professional Japanese font (Noto Sans JP or similar)
- Text should be anti-aliased and pixel-perfect
- NO spelling mistakes or character corruption
- Maintain same font weights as reference (bold headline, medium subcopy, bold CTA)

QUALITY REQUIREMENTS:
- Professional commercial advertising quality matching reference
- High visual impact and polish
- {aspect_ratio} aspect ratio, 2K resolution
- No watermarks, no template artifacts

IMPORTANT: Create a COMPLETE NEW BANNER with the reference layout but NEW text and colors. Do NOT copy the reference text."""

        logger.info(f"Reference-based banner prompt length: {len(prompt)} chars")

        return self._generate_with_reference(prompt, reference_image, aspect_ratio, max_retries)

    def _generate_with_reference(
        self,
        prompt: str,
        reference_image: PIL.Image.Image,
        aspect_ratio: str,
        max_retries: int
    ) -> str:
        """
        Generate image with reference using retry logic

        Args:
            prompt: Generation prompt
            reference_image: PIL Image to use as reference
            aspect_ratio: Aspect ratio
            max_retries: Maximum retries

        Returns:
            Path to generated image file
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                logger.info(f"Reference-based generation attempt {attempt + 1}/{max_retries + 1}")

                # DEBUG: Log the actual prompt being sent
                logger.info(f"MODEL: {self.model}")
                logger.info(f"PROMPT LENGTH: {len(prompt)} chars")
                logger.info(f"PROMPT PREVIEW: {prompt[:200]}...")
                logger.info(f"ASPECT_RATIO: {aspect_ratio}, IMAGE_SIZE: 2K")
                logger.info(f"REFERENCE IMAGE SIZE: {reference_image.size}, MODE: {reference_image.mode}")

                # Call Gemini API with reference image
                # CRITICAL: Must include BOTH 'TEXT' and 'IMAGE' in response_modalities
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=[prompt, reference_image],
                    config=types.GenerateContentConfig(
                        # CRITICAL: Must include BOTH TEXT and IMAGE for Nano Banana Pro reasoning
                        response_modalities=['TEXT', 'IMAGE'],
                        image_config=types.ImageConfig(
                            aspect_ratio=aspect_ratio,
                            image_size="2K"
                        )
                    )
                )

                # Extract and save image
                logger.info(f"Response finish_reason: {response.candidates[0].finish_reason if response.candidates else 'N/A'}")
                logger.info(f"Response has {len(response.parts)} part(s)")

                # Log TEXT part (Nano Banana Pro reasoning)
                for part in response.parts:
                    if part.text:
                        logger.info(f"Nano Banana Pro reasoning (TEXT): {part.text[:300]}...")

                for part in response.parts:
                    if part.inline_data:
                        # Use as_image() method (recommended by official docs)
                        try:
                            generated_image = part.as_image()
                            # Convert PIL Image to bytes
                            import io
                            img_bytes = io.BytesIO()
                            generated_image.save(img_bytes, format='PNG')
                            image_data = img_bytes.getvalue()

                            temp_path = self._save_temp_image(image_data)
                            logger.info(f"Reference-based image generated successfully: {temp_path}")
                            logger.info(f"Image size: {generated_image.size}, mode: {generated_image.mode}, bytes: {len(image_data)}")
                            return temp_path
                        except Exception as img_error:
                            logger.warning(f"Failed to use as_image(), falling back to inline_data.data: {img_error}")
                            # Fallback to direct data access
                            image_data = part.inline_data.data
                            temp_path = self._save_temp_image(image_data)
                            logger.info(f"Reference-based image generated successfully (fallback): {temp_path}")
                            logger.info(f"Image bytes (fallback): {len(image_data)}")
                            return temp_path

                # Log detailed error information
                logger.error(f"No image data in response. Response: {response}")
                if response.candidates:
                    logger.error(f"Finish reason: {response.candidates[0].finish_reason}")
                    logger.error(f"Safety ratings: {response.candidates[0].safety_ratings}")
                raise Exception("No image data in response")

            except Exception as e:
                last_error = e
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries:
                    logger.info("Retrying...")
                    continue

        # All retries failed
        logger.error(f"Reference-based image generation failed after {max_retries + 1} attempts: {last_error}")
        raise Exception(f"Reference-based image generation failed: {str(last_error)}")

    def edit_background_vertical(
        self,
        image_path: str,
        prompt: str,
        aspect_ratio: str,
        max_retries: int = 1
    ) -> str:
        """
        Edit background image to vertical format using Gemini

        Args:
            image_path: Path to source image (used for reference)
            prompt: Generation prompt with style description
            aspect_ratio: Target aspect ratio (9:16 or 4:5)
            max_retries: Maximum number of retries on failure

        Returns:
            Path to generated vertical image
        """
        logger.info(f"Generating vertical background with {self.model}: {aspect_ratio}")

        # Regenerate with vertical aspect ratio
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
            Path to generated image file
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                logger.info(f"Image generation attempt {attempt + 1}/{max_retries + 1}")

                # DEBUG: Log the actual prompt being sent
                logger.info(f"MODEL: {self.model}")
                logger.info(f"PROMPT LENGTH: {len(prompt)} chars")
                logger.info(f"PROMPT PREVIEW: {prompt[:200]}...")
                logger.info(f"ASPECT_RATIO: {aspect_ratio}, IMAGE_SIZE: 2K")

                # Call Gemini API with new SDK
                # CRITICAL: Must include BOTH 'TEXT' and 'IMAGE' in response_modalities
                # TEXT enables Nano Banana Pro's advanced reasoning ("Thinking") for better quality
                # Use 2K resolution for balance between quality and speed
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        # CRITICAL: Must include BOTH TEXT and IMAGE for Nano Banana Pro reasoning
                        response_modalities=['TEXT', 'IMAGE'],
                        image_config=types.ImageConfig(
                            aspect_ratio=aspect_ratio,
                            image_size="2K"  # Options: "1K", "2K", "4K"
                        )
                    )
                )

                # Extract and save image
                logger.info(f"Response finish_reason: {response.candidates[0].finish_reason if response.candidates else 'N/A'}")
                logger.info(f"Response has {len(response.parts)} part(s)")

                # Log TEXT part (Nano Banana Pro reasoning)
                for part in response.parts:
                    if part.text:
                        logger.info(f"Nano Banana Pro reasoning (TEXT): {part.text[:300]}...")

                for part in response.parts:
                    if part.inline_data:
                        # Use as_image() method (recommended by official docs)
                        try:
                            generated_image = part.as_image()
                            # Convert PIL Image to bytes
                            import io
                            img_bytes = io.BytesIO()
                            generated_image.save(img_bytes, format='PNG')
                            image_data = img_bytes.getvalue()

                            temp_path = self._save_temp_image(image_data)
                            logger.info(f"Image generated successfully: {temp_path}")
                            logger.info(f"Image size: {generated_image.size}, mode: {generated_image.mode}, bytes: {len(image_data)}")
                            return temp_path
                        except Exception as img_error:
                            logger.warning(f"Failed to use as_image(), falling back to inline_data.data: {img_error}")
                            # Fallback to direct data access
                            image_data = part.inline_data.data
                            temp_path = self._save_temp_image(image_data)
                            logger.info(f"Image generated successfully (fallback): {temp_path}")
                            logger.info(f"Image bytes (fallback): {len(image_data)}")
                            return temp_path

                # Log detailed error information
                logger.error(f"No image data in response. Response: {response}")
                if response.candidates:
                    logger.error(f"Finish reason: {response.candidates[0].finish_reason}")
                    logger.error(f"Safety ratings: {response.candidates[0].safety_ratings}")
                raise Exception("No image data in response")

            except Exception as e:
                last_error = e
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries:
                    logger.info("Retrying...")
                    continue

        # All retries failed
        logger.error(f"Image generation failed after {max_retries + 1} attempts: {last_error}")
        raise Exception(f"Image generation failed: {str(last_error)}")

    def _save_temp_image(self, image_data: bytes) -> str:
        """Save image data to temporary file and return path"""
        # Create temp directory
        temp_dir = Path(tempfile.gettempdir()) / "lp_banner_bg"
        temp_dir.mkdir(exist_ok=True)

        # Generate unique filename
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






def create_background_prompt(design_hint: str, ensure_no_text: bool = True, aspect_ratio: str = "1:1") -> str:
    """
    Create enhanced background generation prompt from design hint

    Simplified version that preserves the original design_hint as primary instruction

    Args:
        design_hint: Design direction from concept (from text_ai.py)
        ensure_no_text: Whether to explicitly add "no text" instruction
        aspect_ratio: Aspect ratio for composition optimization (1:1, 4:5, 9:16)

    Returns:
        Complete enhanced background generation prompt
    """

    # Start with base design hint (most important)
    prompt_parts = [design_hint]

    # Add aspect ratio specific composition guidance if needed
    if aspect_ratio != "1:1":
        composition_guide = _get_composition_guidance(aspect_ratio)
        if composition_guide:
            prompt_parts.append(composition_guide)

    # Add minimal quality keywords
    prompt_parts.append("high quality, 8K resolution, professional render")

    # Add essential exclusions
    if ensure_no_text:
        prompt_parts.append("IMPORTANT: No text, no letters, no words, no UI elements, background only")

    # Combine all parts with proper separators
    final_prompt = ". ".join(prompt_parts)

    return final_prompt


def _get_composition_guidance(aspect_ratio: str) -> str:
    """
    Get composition guidance based on aspect ratio
    
    Args:
        aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
    
    Returns:
        Composition guidance string
    """
    aspect_ratio = aspect_ratio.lower().replace(":", "x")
    
    composition_guides = {
        "1x1": "centered balanced composition, symmetric layout optimized for square format, equal visual weight on all sides, focal point in center",
        
        "1:1": "centered balanced composition, symmetric layout optimized for square format, equal visual weight on all sides, focal point in center",
        
        "4x5": "portrait composition optimized for 4:5 aspect ratio, vertical emphasis with rule of thirds, top third for headline space (lighter/brighter area), bottom two-thirds for visual interest",
        
        "4:5": "portrait composition optimized for 4:5 aspect ratio, vertical emphasis with rule of thirds, top third for headline space (lighter/brighter area), bottom two-thirds for visual interest",
        
        "9x16": "vertical storytelling composition for 9:16 aspect ratio, tall dramatic layout, top section bright and clean for text overlay, middle section with main visual elements, bottom section for CTA area, strong vertical flow from top to bottom",
        
        "9:16": "vertical storytelling composition for 9:16 aspect ratio, tall dramatic layout, top section bright and clean for text overlay, middle section with main visual elements, bottom section for CTA area, strong vertical flow from top to bottom"
    }
    
    return composition_guides.get(aspect_ratio, composition_guides.get(aspect_ratio.replace("x", ":"), ""))


def create_vertical_expansion_prompt(original_prompt: str, aspect_ratio: str) -> str:
    """
    Create prompt for vertical expansion

    Args:
        original_prompt: Original background generation prompt
        aspect_ratio: Target aspect ratio (9:16 or 4:5)

    Returns:
        Vertical generation prompt with composition optimization
    """
    # Extract the design_hint portion (before quality keywords)
    # This is a simplified approach - assumes original_prompt contains design_hint at start
    parts = original_prompt.split(". professional commercial photography")
    design_hint = parts[0] if parts else original_prompt

    if aspect_ratio == "9:16" or aspect_ratio == "9x16":
        direction = "Create a tall vertical composition (9:16 aspect ratio) with the same style and mood. Optimize composition for vertical format with strong top-to-bottom flow."
    elif aspect_ratio == "4:5" or aspect_ratio == "4x5":
        direction = "Create a portrait composition (4:5 aspect ratio) with the same style and mood. Optimize composition for portrait format with vertical emphasis."
    else:
        direction = f"Create a {aspect_ratio} composition with the same style and mood."

    # Reconstruct with new composition guidance
    vertical_prompt = f"{direction} Style: {design_hint}"

    # Re-apply quality enhancements using create_background_prompt
    return create_background_prompt(vertical_prompt, ensure_no_text=True, aspect_ratio=aspect_ratio)


def select_reference_image(industry: str) -> str:
    """
    Select a random reference image based on industry

    Args:
        industry: Industry category (e.g., "SaaS", "E-commerce", "Finance")

    Returns:
        Path to selected reference image
    """
    # Map industry names to directory names
    industry_map = {
        "SaaS": "tech_saas",
        "Technology": "tech_saas",
        "Tech": "tech_saas",
        "E-commerce": "ecommerce",
        "Ecommerce": "ecommerce",
        "EC": "ecommerce",
        "Finance": "finance",
        "Financial": "finance",
        "Banking": "finance",
        "Healthcare": "health",
        "Health": "health",
        "Medical": "health",
        "Luxury": "luxury",
        "Premium": "luxury",
        "High-end": "luxury",
        "Education": "education",
        "Learning": "education",
        "Training": "education",
        "Real Estate": "real_estate",
        "Property": "real_estate",
        "Housing": "real_estate",
    }

    # Get directory name (fallback to default if not found)
    dir_name = industry_map.get(industry, "default")

    # Get reference directory path
    project_root = Path(__file__).parent.parent
    ref_dir = project_root / "assets" / "references" / dir_name

    # If directory doesn't exist or is empty, use default
    if not ref_dir.exists() or not any(ref_dir.glob("*.png")):
        logger.warning(f"Reference directory not found or empty: {ref_dir}, using default")
        ref_dir = project_root / "assets" / "references" / "default"

    # Get all PNG files in directory
    ref_files = list(ref_dir.glob("*.png"))

    if not ref_files:
        raise FileNotFoundError(f"No reference images found in {ref_dir}")

    # Select random reference
    selected = random.choice(ref_files)
    logger.info(f"Selected reference image: {selected} (industry: {industry} -> {dir_name})")

    return str(selected)

