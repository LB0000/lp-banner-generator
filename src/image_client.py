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

    def generate_banner_from_references(
        self,
        reference_image_paths: list[str],
        headline: str,
        subcopy: str,
        cta: str,
        brand_colors: list[str],
        aspect_ratio: str = "1:1",
        max_retries: int = 1,
        product_context: Optional[dict] = None
    ) -> str:
        """
        Generate banner using multiple reference images with 2-stage approach

        Stage 1: Analyze multiple references to extract common design patterns
        Stage 2: Generate banner based on extracted patterns

        Args:
            reference_image_paths: List of paths to reference banner images (2-3 recommended)
            headline: Main headline text (Japanese OK)
            subcopy: Subcopy text (Japanese OK)
            cta: Call-to-action button text (Japanese OK)
            brand_colors: List of brand colors (hex codes like ["#FF6B6B", "#4ECDC4"])
            aspect_ratio: Aspect ratio (1:1, 4:5, 9:16)
            max_retries: Maximum number of retries on failure
            product_context: Optional dict with product/service info for visual elements
                - industry: Industry category (e.g., "SaaS", "E-commerce", "Health")
                - lp_summary: Brief description of product/service
                - target_persona: Target audience description

        Returns:
            Path to generated banner image file

        Raises:
            Exception: If generation fails after retries
        """
        logger.info(f"Generating banner from {len(reference_image_paths)} references (2-stage approach)")
        logger.info(f"References: {[Path(p).name for p in reference_image_paths]}")
        logger.info(f"Headline: {headline}")
        logger.info(f"Subcopy: {subcopy}")
        logger.info(f"CTA: {cta}")
        logger.info(f"Brand colors: {brand_colors}")
        logger.info(f"Product context: {product_context}")

        # Load reference images
        reference_images = []
        for path in reference_image_paths:
            if not Path(path).exists():
                logger.warning(f"Reference image not found, skipping: {path}")
                continue
            try:
                img = PIL.Image.open(path)
                reference_images.append(img)
            except Exception as e:
                logger.warning(f"Failed to load reference image {path}: {e}")

        if not reference_images:
            raise FileNotFoundError("No valid reference images found")

        logger.info(f"Loaded {len(reference_images)} reference images")

        # Stage 1: Analyze references to extract design patterns
        layout_description = self._analyze_reference_layouts(reference_images)
        logger.info(f"Stage 1 complete - Layout analysis: {layout_description[:200]}...")

        # Stage 2: Generate banner with explicit layout instructions
        color_palette = ", ".join(brand_colors) if brand_colors else "modern professional colors"

        # Build visual elements section based on product context
        visual_elements_section = self._build_visual_elements_prompt(product_context)

        generation_prompt = f"""Create a professional Japanese advertising banner with the following EXACT specifications:

=== LAYOUT STRUCTURE (from reference analysis) ===
{layout_description}

=== TEXT CONTENT (CRITICAL - render exactly as written) ===
【見出し / Headline】: {headline}
【サブコピー / Subcopy】: {subcopy}
【CTAボタン / CTA Button】: {cta}

=== VISUAL ELEMENTS (IMPORTANT - include relevant imagery) ===
{visual_elements_section}

=== COLOR SCHEME ===
Brand colors: {color_palette}
- Apply these colors to background, accents, and CTA button
- Ensure high contrast for text readability
- Create harmonious color scheme

=== TEXT RENDERING (CRITICAL) ===
- Render ALL Japanese text EXACTLY as provided above
- Font: Professional Japanese sans-serif (Noto Sans JP, Hiragino, or similar)
- Headline: Bold, largest size, high contrast
- Subcopy: Medium weight, readable size
- CTA: Bold, inside colored button with rounded corners
- Anti-aliased, pixel-perfect rendering
- NO character corruption, NO spelling changes

=== OUTPUT REQUIREMENTS ===
- Aspect ratio: {aspect_ratio}
- Resolution: 2K (high quality)
- Professional advertising quality with compelling visual elements
- Clean, modern design with product-relevant imagery
- No watermarks or artifacts

Generate the banner image now."""

        logger.info(f"Stage 2 - Generation prompt length: {len(generation_prompt)} chars")

        return self._generate_with_retry(generation_prompt, aspect_ratio, max_retries)

    def _build_visual_elements_prompt(self, product_context: Optional[dict]) -> str:
        """
        Build visual elements section of the prompt based on product context

        Args:
            product_context: Dict with industry, lp_summary, target_persona

        Returns:
            Visual elements prompt section
        """
        if not product_context:
            return self._get_default_visual_elements()

        industry = product_context.get("industry", "").lower()
        lp_summary = product_context.get("lp_summary", "")
        target_persona = product_context.get("target_persona", "")

        # Industry-specific visual recommendations
        industry_visuals = {
            "saas": {
                "people": "Professional business person using laptop/tablet, modern office environment",
                "elements": "Dashboard UI mockups, data visualization graphics, cloud icons, integration diagrams",
                "style": "Clean tech aesthetic, floating UI elements, gradient overlays"
            },
            "tech": {
                "people": "Young professional or developer, casual but smart appearance",
                "elements": "Code snippets, device mockups (laptop, phone), abstract tech patterns",
                "style": "Futuristic, dark mode aesthetic, neon accents, geometric shapes"
            },
            "e-commerce": {
                "people": "Happy customer holding product, lifestyle shot, diverse representation",
                "elements": "Product images, shopping bags, discount badges, star ratings",
                "style": "Vibrant, energetic, promotional feel with sale graphics"
            },
            "ecommerce": {
                "people": "Happy customer holding product, lifestyle shot, diverse representation",
                "elements": "Product images, shopping bags, discount badges, star ratings",
                "style": "Vibrant, energetic, promotional feel with sale graphics"
            },
            "finance": {
                "people": "Confident professional in business attire, trustworthy appearance",
                "elements": "Growth charts, upward arrows, coin/money graphics (abstract), security icons",
                "style": "Professional, trustworthy, blue/green tones, clean lines"
            },
            "health": {
                "people": "Healthy, active person smiling, doctor/medical professional (if relevant)",
                "elements": "Heart icons, wellness symbols, nature elements, medical icons (subtle)",
                "style": "Fresh, clean, calming colors (blue, green, white), natural imagery"
            },
            "healthcare": {
                "people": "Healthy, active person smiling, doctor/medical professional (if relevant)",
                "elements": "Heart icons, wellness symbols, nature elements, medical icons (subtle)",
                "style": "Fresh, clean, calming colors (blue, green, white), natural imagery"
            },
            "education": {
                "people": "Engaged student or instructor, diverse age groups learning",
                "elements": "Books, graduation caps, certificates, learning icons, progress indicators",
                "style": "Inspiring, aspirational, warm and encouraging colors"
            },
            "luxury": {
                "people": "Elegant, sophisticated person, aspirational lifestyle",
                "elements": "Premium product shots, gold/silver accents, minimal decorative elements",
                "style": "High-end, minimal, black/gold/white palette, elegant typography"
            },
            "real_estate": {
                "people": "Happy family or couple, professional real estate agent",
                "elements": "Beautiful property images, home icons, location pins, floor plans",
                "style": "Warm, inviting, lifestyle-focused, natural lighting"
            },
            "beauty": {
                "people": "Beautiful model with glowing skin, close-up portrait, diverse beauty",
                "elements": "Product swatches, before/after hints, sparkle effects, flower petals",
                "style": "Soft, luminous, feminine or unisex depending on brand, pastel or bold colors"
            },
            "fitness": {
                "people": "Athletic person in action, muscular build, determined expression",
                "elements": "Gym equipment silhouettes, progress bars, energy effects, motion blur",
                "style": "Dynamic, energetic, bold colors, strong contrast"
            }
        }

        # Get industry-specific visuals or default
        visuals = industry_visuals.get(industry, {
            "people": "Professional person relevant to the service, approachable and trustworthy",
            "elements": "Relevant icons and graphics that support the message",
            "style": "Modern, professional, clean design"
        })

        # Build the visual elements prompt
        prompt_parts = [
            f"**PEOPLE/MODELS**: {visuals['people']}",
            f"**GRAPHIC ELEMENTS**: {visuals['elements']}",
            f"**VISUAL STYLE**: {visuals['style']}"
        ]

        # Add context-specific guidance
        if lp_summary:
            prompt_parts.append(f"**PRODUCT CONTEXT**: This banner is for: {lp_summary[:150]}")

        if target_persona:
            prompt_parts.append(f"**TARGET AUDIENCE**: Design should appeal to: {target_persona[:100]}")

        # Add general guidelines
        prompt_parts.extend([
            "",
            "**COMPOSITION GUIDELINES**:",
            "- Include at least ONE relevant person/model or product image (not just abstract shapes)",
            "- Person/product should be positioned to complement text, not overlap",
            "- Use lifestyle imagery that resonates with the target audience",
            "- Balance visual elements with text areas - ensure text remains readable",
            "- Create depth with layered elements (foreground person, midground graphics, background)"
        ])

        return "\n".join(prompt_parts)

    def _get_default_visual_elements(self) -> str:
        """Return default visual elements when no product context is available"""
        return """**PEOPLE/MODELS**: Include a professional, approachable person relevant to the service
**GRAPHIC ELEMENTS**: Modern icons, abstract shapes, subtle decorative elements
**VISUAL STYLE**: Clean, professional, contemporary design

**COMPOSITION GUIDELINES**:
- Include at least ONE relevant person/model or compelling product visual
- Person should be positioned to complement text areas, not overlap with headlines
- Create depth with layered elements (foreground, midground, background)
- Balance visual interest with text readability
- Use lifestyle imagery that creates emotional connection"""

    def _analyze_reference_layouts(self, reference_images: list[PIL.Image.Image]) -> str:
        """
        Stage 1: Analyze multiple reference images to extract common design patterns

        Args:
            reference_images: List of PIL Images to analyze

        Returns:
            Detailed layout description string
        """
        logger.info(f"Analyzing {len(reference_images)} reference images for layout patterns...")

        # Build analysis prompt with all reference images
        analysis_prompt = """Analyze these advertising banner reference images and extract the COMMON design patterns.

For each of the following aspects, describe the BEST practices you observe:

1. LAYOUT STRUCTURE:
   - Text positioning (where is headline, subcopy, CTA?)
   - Visual hierarchy (size relationships, spacing)
   - Composition balance (centered, left-aligned, asymmetric?)

2. TYPOGRAPHY:
   - Headline style (size, weight, alignment)
   - Subcopy style (size, weight, line spacing)
   - CTA button style (shape, size, text style)

3. VISUAL ELEMENTS:
   - Background treatment (solid, gradient, image, pattern?)
   - Color usage patterns
   - Decorative elements (icons, shapes, lines?)

4. SPACING & MARGINS:
   - Padding around edges
   - Space between text elements
   - CTA button margins

Provide a CONCRETE, ACTIONABLE layout specification that can be used to generate a new banner.
Be specific with positions (top/center/bottom, percentages if possible).
Focus on the COMMON patterns across all references."""

        try:
            # Call Gemini Vision API for analysis
            contents = [analysis_prompt] + reference_images

            response = self.client.models.generate_content(
                model="gemini-2.5-pro",  # Use text model for analysis
                contents=contents,
                config=types.GenerateContentConfig(
                    response_modalities=['TEXT'],
                    temperature=0.3  # Lower temperature for consistent analysis
                )
            )

            if response.text:
                logger.info("Layout analysis completed successfully")
                return response.text
            else:
                logger.warning("No text in analysis response, using default layout")
                return self._get_default_layout_description()

        except Exception as e:
            logger.error(f"Layout analysis failed: {e}, using default layout")
            return self._get_default_layout_description()

    def _get_default_layout_description(self) -> str:
        """Return default layout description when analysis fails"""
        return """LAYOUT STRUCTURE:
- Headline: Top-center, 20% from top edge, bold large text
- Subcopy: Center, below headline with 5% gap, medium weight
- CTA Button: Bottom-center, 15% from bottom edge, pill-shaped with bold text

TYPOGRAPHY:
- Headline: 48-64px equivalent, bold/black weight, centered
- Subcopy: 24-32px equivalent, regular/medium weight, centered, max 2 lines
- CTA: 20-28px equivalent, bold, white text on colored button

VISUAL ELEMENTS:
- Background: Gradient or solid color with subtle texture
- CTA Button: Rounded rectangle (pill shape), gradient fill, subtle shadow

SPACING:
- Edge padding: 8-10% on all sides
- Headline to subcopy gap: 5%
- Subcopy to CTA gap: 8%
- CTA internal padding: 15px vertical, 40px horizontal"""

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
        Generate banner using single reference image (legacy method)

        For better results, use generate_banner_from_references() with multiple references.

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
        """
        # Delegate to multi-reference method with single image
        return self.generate_banner_from_references(
            reference_image_paths=[reference_image_path],
            headline=headline,
            subcopy=subcopy,
            cta=cta,
            brand_colors=brand_colors,
            aspect_ratio=aspect_ratio,
            max_retries=max_retries
        )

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


def select_reference_images(
    count: int = 3,
    aspect_ratio: str = "1:1",
    min_size: int = 400
) -> list[str]:
    """
    Select multiple reference images with smart filtering

    Filters images based on:
    - Aspect ratio compatibility (square-ish for 1:1, vertical for 9:16, etc.)
    - Minimum size threshold
    - Excludes non-image files

    Args:
        count: Number of reference images to select (default: 3)
        aspect_ratio: Target aspect ratio for filtering (1:1, 4:5, 9:16)
        min_size: Minimum dimension in pixels (default: 400)

    Returns:
        List of paths to selected reference images
    """
    project_root = Path(__file__).parent.parent
    ref_dir = project_root / "assets" / "references" / "creative"

    if not ref_dir.exists():
        raise FileNotFoundError(f"Reference directory not found: {ref_dir}")

    # Get all image files
    all_files = []
    for ext in ["*.png", "*.PNG", "*.jpg", "*.JPG", "*.jpeg", "*.JPEG"]:
        all_files.extend(ref_dir.glob(ext))

    # Filter by size and aspect ratio
    valid_files = []
    target_ratio = _parse_aspect_ratio(aspect_ratio)

    for file_path in all_files:
        try:
            with PIL.Image.open(file_path) as img:
                width, height = img.size

                # Check minimum size
                if width < min_size or height < min_size:
                    continue

                # Check aspect ratio compatibility
                img_ratio = width / height

                if target_ratio == 1.0:  # Square (1:1)
                    # Accept images with ratio between 0.7 and 1.4 (somewhat square)
                    if 0.7 <= img_ratio <= 1.4:
                        valid_files.append((file_path, abs(img_ratio - 1.0)))
                elif target_ratio < 1.0:  # Vertical (9:16, 4:5)
                    # Accept vertical images
                    if img_ratio < 1.0:
                        valid_files.append((file_path, abs(img_ratio - target_ratio)))
                else:  # Horizontal (16:9)
                    # Accept horizontal images
                    if img_ratio > 1.0:
                        valid_files.append((file_path, abs(img_ratio - target_ratio)))

        except Exception as e:
            logger.debug(f"Could not process {file_path}: {e}")
            continue

    if not valid_files:
        logger.warning(f"No valid images found for {aspect_ratio}, using all images")
        # Fallback: use all images without filtering
        valid_files = [(f, 0) for f in all_files[:20]]

    # Sort by aspect ratio similarity and select
    valid_files.sort(key=lambda x: x[1])

    # Select 'count' images, prioritizing best aspect ratio matches
    # But also add some randomness to avoid always picking the same ones
    if len(valid_files) > count * 2:
        # Take best matches and randomly sample from them
        best_matches = valid_files[:count * 3]
        selected = random.sample(best_matches, min(count, len(best_matches)))
    else:
        selected = valid_files[:count]

    selected_paths = [str(f[0]) for f in selected]

    logger.info(f"Selected {len(selected_paths)} reference images for {aspect_ratio} "
                f"(filtered from {len(all_files)} total, {len(valid_files)} valid)")
    for path in selected_paths:
        logger.info(f"  - {Path(path).name}")

    return selected_paths


def select_reference_image(industry: str = None) -> str:
    """
    Select a single random reference image (legacy function)

    For better results, use select_reference_images() with count=3.

    Args:
        industry: Industry category (currently unused)

    Returns:
        Path to selected reference image
    """
    images = select_reference_images(count=1, aspect_ratio="1:1")
    return images[0] if images else None


def _parse_aspect_ratio(aspect_ratio: str) -> float:
    """Parse aspect ratio string to float value"""
    aspect_ratio = aspect_ratio.lower().replace("x", ":")
    if ":" in aspect_ratio:
        parts = aspect_ratio.split(":")
        try:
            return float(parts[0]) / float(parts[1])
        except (ValueError, ZeroDivisionError):
            return 1.0
    return 1.0

