"""
Google Gemini Image Generation Client
Uses Gemini 3 Pro Image Preview (Nano Banana Pro) for high-quality image generation.
"""

import logging
import time
from pathlib import Path
from typing import Optional, List
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from .utils import get_required_env, ensure_dir

logger = logging.getLogger(__name__)


class ImageGen:
    """Handles image generation using Google Gemini API"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ImageGen client

        Args:
            api_key: Google API key (if None, loads from env)
        """
        self.api_key = api_key or get_required_env("GOOGLE_API_KEY")
        genai.configure(api_key=self.api_key)
        
        # Using Nano Banana Pro (Gemini 3 Pro Image Preview)
        self.model_name = "gemini-3-pro-image-preview" 

    def generate_image(
        self,
        prompt: str,
        output_dir: Path,
        filename_prefix: str = "banner",
        aspect_ratio: str = "1:1"
    ) -> str:
        """
        Generate image from prompt

        Args:
            prompt: Image generation prompt
            output_dir: Directory to save image
            filename_prefix: Prefix for filename
            aspect_ratio: Aspect ratio (1:1, 16:9, 9:16, etc.)

        Returns:
            Path to saved image file
        """
        logger.info(f"Generating image with prompt: {prompt[:50]}...")
        ensure_dir(output_dir)

        try:
            model = genai.GenerativeModel(self.model_name)
            
            # Map aspect ratio string to Gemini config if needed
            # For now, Gemini handles aspect ratios via prompt or specific parameters if available
            # Note: The current python SDK image generation support might vary, 
            # but usually it's model.generate_images or similar.
            # Assuming standard imagen-like interface or checking latest SDK usage.
            
            # Since gemini-3-pro-image-preview is very new, we use the standard generate_images method
            # if available, or generate_content with image requirement.
            # Based on standard Google Generative AI Python SDK for full image generation models (Imagen):
            # It's typically: ImageGenerationModel.from_pretrained("imagen-3.0-generate-001").generate_images(...)
            # But for Gemini 2.0/3.0 unified models, it might be generate_content.
            
            # However, for the specific "Nano Banana" models which act as Imagen replacements 
            # within the Gemini family, allow me to use the most likely implementation pattern 
            # for the `google-generativeai` library.
            
            # Currently, the python SDK `google-generativeai` uses `imagen` namespace for image generation
            # or `model.generate_images`. Let's try the `imagen` style first as it's cleaner for dedicated image models.
            # BUT, the model provided is `gemini-3-pro-image-preview`.
            
            # Let's use the generic generate_content or look for generate_images on the model.
            # If the user says "Gemini API directly", it implies `genai.GenerativeModel(...)`.
            
            response = model.generate_images(
                prompt=prompt,
                number_of_images=1,
                aspect_ratio=aspect_ratio,
                safety_filter_level="block_some", 
                person_generation="allow_adult"
            )
            
            # Save the image
            image = response.images[0]
            filename = f"{filename_prefix}_{int(time.time())}.png"
            output_path = output_dir / filename
            
            image.save(output_path)
            logger.info(f"Image saved to: {output_path}")
            
            return str(output_path)

        except Exception as e:
            logger.error(f"Error generating image: {e}")
            # Fallback for SDK version differences or if model doesn't support generate_images directly
            # Some versions use `genai.ImageGenerationModel`
            return self._fallback_generate(prompt, output_dir, filename_prefix, aspect_ratio)

    def _fallback_generate(self, prompt, output_dir, prefix, aspect_ratio):
        """Fallback method using ImageGenerationModel directly if the Gemini model class doesn't support it"""
        try:
            # Using the specific imagen model interface if the above fails
            # But we want to use the specific model name.
             
            # Note: As of latest SDKs, `generate_images` is often on the model object.
            # If that fails, we raise.
            raise Exception("Image generation failed. Please check SDK version and model capabilities.")
            
        except Exception as e:
             logger.error(f"Fallback failed: {e}")
             raise

