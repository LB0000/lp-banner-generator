#!/usr/bin/env python3
"""
Create minimal placeholder reference images without PIL dependency
Creates simple colored rectangles for testing
"""

from pathlib import Path

# Binary data for a minimal 1080x1080 PNG (solid color)
# This is a base64 encoded minimal PNG that we'll create programmatically


def create_minimal_png(output_path: str, color_rgb: tuple = (45, 55, 72)):
    """
    Create a minimal solid color PNG without PIL
    Uses PNG file format specification to create a simple 1x1 pixel image
    then we'll just note that real images should be added
    """
    # For simplicity, just create info files instructing to add real images
    output_path = Path(output_path)
    info_file = output_path.parent / "README.txt"

    with open(info_file, 'w') as f:
        f.write("=== REFERENCE IMAGE PLACEHOLDER ===\n\n")
        f.write("This directory needs a real reference banner image.\n\n")
        f.write("Requirements:\n")
        f.write("- Size: 1080x1080 pixels (1:1 square)\n")
        f.write("- Format: PNG\n")
        f.write("- Filename: ref_01.png, ref_02.png, etc.\n")
        f.write("- Content: High-quality advertising banner with clear text layout\n\n")
        f.write("Sources for reference images:\n")
        f.write("1. Google Display Ads Gallery\n")
        f.write("2. Facebook/Instagram Ad Library\n")
        f.write("3. Pinterest Ad Examples\n")
        f.write("4. Professional advertising portfolios\n\n")
        f.write("Layout requirements:\n")
        f.write("- Clear headline area (top/center)\n")
        f.write("- Visible subcopy/body text (middle)\n")
        f.write("- Prominent CTA button (bottom)\n")
        f.write("- High contrast text\n")

    print(f"Created info file: {info_file}")


def main():
    """Create placeholder info files for all industry categories"""

    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    ref_base_dir = project_root / "assets" / "references"

    industries = {
        "default": (45, 55, 72),
        "tech_saas": (30, 41, 59),
        "ecommerce": (220, 38, 38),
        "finance": (17, 24, 39),
        "health": (255, 255, 255),
        "luxury": (0, 0, 0),
        "education": (37, 99, 235),
        "real_estate": (71, 85, 105)
    }

    for industry, color in industries.items():
        industry_dir = ref_base_dir / industry
        industry_dir.mkdir(parents=True, exist_ok=True)

        output_path = industry_dir / "ref_01.png"
        create_minimal_png(str(output_path), color)

    print(f"\n✅ Created info files for {len(industries)} industry directories")
    print(f"📁 Location: {ref_base_dir}")
    print("\n" + "="*70)
    print("⚠️  CRITICAL: You must add real reference images before using the system!")
    print("="*70)
    print("\nQuick start (minimum setup):")
    print("1. Find ONE high-quality 1080x1080 advertising banner (PNG format)")
    print("2. Save it as: assets/references/default/ref_01.png")
    print("3. The system will use this as fallback for all industries")
    print("\nFor best results:")
    print("- Add 2-3 reference images per industry directory")
    print("- Use professional advertising banners with clear layouts")
    print("- Ensure text areas are visible and well-defined")


if __name__ == "__main__":
    main()
