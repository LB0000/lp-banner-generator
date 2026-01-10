"""
Banner renderer - converts HTML/CSS templates to PNG images
"""

import logging
import base64
from pathlib import Path
from typing import Optional
from playwright.sync_api import sync_playwright

from .schema import BannerSpec
from .banner_specs import load_template_config
from .utils import get_run_dir, ensure_dir, get_banner_filename

logger = logging.getLogger(__name__)


class BannerRenderer:
    """Renders banner images from HTML templates and specifications"""

    def __init__(self, templates_dir: Optional[Path] = None):
        """
        Initialize renderer

        Args:
            templates_dir: Path to templates directory
        """
        if templates_dir is None:
            templates_dir = Path(__file__).parent.parent / "templates"

        self.templates_dir = templates_dir

    def _convert_to_data_url(self, image_path: str) -> str:
        """Convert local file path or URL to data URL for HTML embedding"""
        # If it's already a URL, return as-is
        if image_path.startswith('http://') or image_path.startswith('https://'):
            return image_path

        # If it's a data URL, return as-is
        if image_path.startswith('data:'):
            return image_path

        # Convert local file path to data URL
        try:
            path = Path(image_path)
            if path.exists():
                with open(path, 'rb') as f:
                    image_data = base64.b64encode(f.read()).decode('utf-8')
                    return f"data:image/png;base64,{image_data}"
        except Exception as e:
            logger.warning(f"Failed to convert {image_path} to data URL: {e}")

        # Fallback: return original path
        return image_path

    def render(self, spec: BannerSpec) -> Path:
        """
        Render banner to PNG

        Args:
            spec: BannerSpec with all required data

        Returns:
            Path to rendered PNG file

        Raises:
            Exception: If rendering fails
        """
        logger.info(f"Rendering banner: C{spec.concept_id:02d}_{spec.template_id}_{spec.width}x{spec.height}")

        if not spec.bg_image_url:
            raise ValueError("BannerSpec must have bg_image_url set before rendering")

        # Load template
        template_config = load_template_config(spec.template_id)
        layout = template_config.get_layout(spec.size_key)

        # Create HTML
        html = self._create_html(spec, template_config, layout)

        # Render to PNG
        output_path = self._render_html_to_png(html, spec)

        # Update spec with output path
        spec.output_path = str(output_path)

        logger.info(f"Rendered banner: {output_path}")
        return output_path

    def _create_html(
        self,
        spec: BannerSpec,
        template_config,
        layout
    ) -> str:
        """Create complete HTML with background and text overlay"""

        # Convert background image to data URL if it's a local file
        bg_url = self._convert_to_data_url(spec.bg_image_url)

        # Basic HTML structure with background and text overlays
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&display=swap');

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            width: {spec.width}px;
            height: {spec.height}px;
            overflow: hidden;
            font-family: 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', 'Hiragino Sans', 'Yu Gothic', 'Meiryo', sans-serif;
            position: relative;
        }}

        .background {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-image: url('{bg_url}');
            background-size: cover;
            background-position: center;
        }}

        .overlay {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.1);
        }}

        .content {{
            position: relative;
            width: 100%;
            height: 100%;
        }}

        .headline {{
            position: absolute;
            top: {layout.headline_position['top']}px;
            left: {layout.headline_position['left']}px;
            width: {layout.headline_position['width']}px;
            height: {layout.headline_position['height']}px;
            font-size: {layout.headline_font_size}px;
            font-weight: 900;
            color: #ffffff;
            text-shadow: 2px 2px 8px rgba(0, 0, 0, 0.8);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            line-height: 1.3;
            word-wrap: break-word;
            overflow: hidden;
        }}

        .subcopy {{
            position: absolute;
            top: {layout.subcopy_position['top']}px;
            left: {layout.subcopy_position['left']}px;
            width: {layout.subcopy_position['width']}px;
            height: {layout.subcopy_position['height']}px;
            font-size: {layout.subcopy_font_size}px;
            font-weight: 500;
            color: #ffffff;
            text-shadow: 1px 1px 4px rgba(0, 0, 0, 0.7);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            line-height: 1.5;
            word-wrap: break-word;
            overflow: hidden;
        }}

        .cta {{
            position: absolute;
            top: {layout.cta_position['top']}px;
            left: {layout.cta_position['left']}px;
            width: {layout.cta_position['width']}px;
            height: {layout.cta_position['height']}px;
            font-size: {layout.cta_font_size}px;
            font-weight: 700;
            color: #ffffff;
            background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
        }}

        .cta::after {{
            content: '▶';
            margin-left: 10px;
            font-size: 0.8em;
        }}
    </style>
</head>
<body>
    <div class="background"></div>
    <div class="overlay"></div>
    <div class="content">
        <div class="headline">{self._escape_html(spec.headline)}</div>
        <div class="subcopy">{self._escape_html(spec.subcopy)}</div>
        <div class="cta">{self._escape_html(spec.cta)}</div>
    </div>
</body>
</html>"""

        return html

    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#x27;"))

    def _render_html_to_png(self, html: str, spec: BannerSpec) -> Path:
        """Render HTML to PNG using Playwright"""

        # Setup output path
        run_dir = get_run_dir(spec.run_id)
        out_dir = ensure_dir(run_dir / "out")

        filename = get_banner_filename(
            spec.concept_id,
            spec.template_id,
            spec.width,
            spec.height
        )
        output_path = out_dir / filename

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    viewport={"width": spec.width, "height": spec.height},
                    device_scale_factor=1
                )
                page = context.new_page()

                # Set content and wait for fonts
                page.set_content(html, wait_until="networkidle")

                # Wait for fonts to load
                page.evaluate("""
                    async () => {
                        await document.fonts.ready;
                    }
                """)

                # Additional wait for images and rendering
                page.wait_for_timeout(2000)

                # Take screenshot
                page.screenshot(
                    path=str(output_path),
                    full_page=False,
                    omit_background=False
                )

                browser.close()

            return output_path

        except Exception as e:
            logger.error(f"Error rendering HTML to PNG: {e}")
            raise


def render_banner(spec: BannerSpec, templates_dir: Optional[Path] = None) -> Path:
    """
    Convenience function to render a banner

    Args:
        spec: BannerSpec with bg_image_url set
        templates_dir: Optional templates directory

    Returns:
        Path to rendered PNG
    """
    renderer = BannerRenderer(templates_dir)
    return renderer.render(spec)
