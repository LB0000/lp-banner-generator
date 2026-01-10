#!/usr/bin/env python3
"""
Create placeholder reference images for testing
Generates simple 1080x1080 banners with clear layout structure
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def create_placeholder_banner(
    output_path: str,
    headline: str = "YOUR HEADLINE HERE",
    subcopy: str = "Supporting text goes here",
    cta: str = "Get Started",
    bg_color: tuple = (45, 55, 72),  # Dark blue-gray
    accent_color: tuple = (99, 102, 241)  # Indigo
):
    """
    Create a placeholder reference banner with clear layout structure

    Args:
        output_path: Path to save the image
        headline: Headline text
        subcopy: Subcopy text
        cta: CTA button text
        bg_color: Background color (RGB)
        accent_color: Accent/CTA color (RGB)
    """
    # Create 1080x1080 image
    img = Image.new('RGB', (1080, 1080), bg_color)
    draw = ImageDraw.Draw(img)

    # Try to use a system font, fallback to default if not available
    try:
        # macOS/Linux fonts
        headline_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
        subcopy_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
        cta_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
    except:
        try:
            # Windows fonts
            headline_font = ImageFont.truetype("arial.ttf", 80)
            subcopy_font = ImageFont.truetype("arial.ttf", 40)
            cta_font = ImageFont.truetype("arial.ttf", 50)
        except:
            # Fallback to default
            headline_font = ImageFont.load_default()
            subcopy_font = ImageFont.load_default()
            cta_font = ImageFont.load_default()

    # Add gradient-like effect (simple two-tone)
    for y in range(1080):
        opacity = int(50 * (y / 1080))
        color = tuple(max(0, c - opacity) for c in bg_color)
        draw.line([(0, y), (1080, y)], fill=color)

    # Draw headline (top third, centered)
    headline_bbox = draw.textbbox((0, 0), headline, font=headline_font)
    headline_width = headline_bbox[2] - headline_bbox[0]
    headline_x = (1080 - headline_width) // 2
    headline_y = 200

    # Headline with shadow
    draw.text((headline_x + 3, headline_y + 3), headline, fill=(0, 0, 0), font=headline_font)
    draw.text((headline_x, headline_y), headline, fill=(255, 255, 255), font=headline_font)

    # Draw subcopy (middle, centered)
    subcopy_bbox = draw.textbbox((0, 0), subcopy, font=subcopy_font)
    subcopy_width = subcopy_bbox[2] - subcopy_bbox[0]
    subcopy_x = (1080 - subcopy_width) // 2
    subcopy_y = 500

    draw.text((subcopy_x + 2, subcopy_y + 2), subcopy, fill=(0, 0, 0), font=subcopy_font)
    draw.text((subcopy_x, subcopy_y), subcopy, fill=(200, 200, 200), font=subcopy_font)

    # Draw CTA button (bottom third, centered)
    cta_bbox = draw.textbbox((0, 0), cta, font=cta_font)
    cta_text_width = cta_bbox[2] - cta_bbox[0]
    cta_text_height = cta_bbox[3] - cta_bbox[1]

    # Button dimensions
    button_width = cta_text_width + 100
    button_height = cta_text_height + 60
    button_x = (1080 - button_width) // 2
    button_y = 750

    # Draw button with gradient
    for i in range(button_height):
        shade = int(20 * (i / button_height))
        btn_color = tuple(min(255, c + shade) for c in accent_color)
        draw.rectangle(
            [button_x, button_y + i, button_x + button_width, button_y + i + 1],
            fill=btn_color
        )

    # Add button border
    draw.rectangle(
        [button_x, button_y, button_x + button_width, button_y + button_height],
        outline=(255, 255, 255),
        width=3
    )

    # Draw CTA text
    cta_text_x = button_x + (button_width - cta_text_width) // 2
    cta_text_y = button_y + (button_height - cta_text_height) // 2
    draw.text((cta_text_x, cta_text_y), cta, fill=(255, 255, 255), font=cta_font)

    # Save image
    img.save(output_path, 'PNG')
    print(f"Created placeholder reference: {output_path}")


def main():
    """Create placeholder references for all industry categories"""

    # Get project root
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    ref_base_dir = project_root / "assets" / "references"

    # Color schemes for different industries
    industry_colors = {
        "default": {
            "bg": (45, 55, 72),      # Dark blue-gray
            "accent": (99, 102, 241)  # Indigo
        },
        "tech_saas": {
            "bg": (30, 41, 59),       # Dark slate
            "accent": (14, 165, 233)  # Sky blue
        },
        "ecommerce": {
            "bg": (220, 38, 38),      # Red
            "accent": (234, 179, 8)   # Yellow
        },
        "finance": {
            "bg": (17, 24, 39),       # Very dark gray
            "accent": (34, 197, 94)   # Green
        },
        "health": {
            "bg": (255, 255, 255),    # White
            "accent": (59, 130, 246)  # Blue
        },
        "luxury": {
            "bg": (0, 0, 0),          # Black
            "accent": (212, 175, 55)  # Gold
        },
        "education": {
            "bg": (37, 99, 235),      # Blue
            "accent": (251, 191, 36)  # Amber
        },
        "real_estate": {
            "bg": (71, 85, 105),      # Slate
            "accent": (168, 85, 247)  # Purple
        }
    }

    # Create one reference for each industry
    for industry, colors in industry_colors.items():
        industry_dir = ref_base_dir / industry
        industry_dir.mkdir(parents=True, exist_ok=True)

        output_path = industry_dir / "ref_01.png"

        create_placeholder_banner(
            str(output_path),
            headline="EXAMPLE HEADLINE",
            subcopy="This is a sample layout reference",
            cta="Click Here",
            bg_color=colors["bg"],
            accent_color=colors["accent"]
        )

    print(f"\n✅ Created {len(industry_colors)} placeholder reference images")
    print(f"📁 Location: {ref_base_dir}")
    print("\n⚠️  IMPORTANT: Replace these placeholders with real high-quality banner images!")
    print("   Collect professional advertising banners from:")
    print("   - Google Display Ads Gallery")
    print("   - Facebook/Instagram Ad Library")
    print("   - Pinterest Ad Examples")
    print("   - Industry websites")


if __name__ == "__main__":
    main()
