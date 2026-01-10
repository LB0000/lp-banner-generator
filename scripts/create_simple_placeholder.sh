#!/bin/bash
# Create simple placeholder reference images using ImageMagick or sips
# Fallback script for when PIL is not available

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REF_DIR="$PROJECT_ROOT/assets/references"

# Colors for different industries (hex format)
declare -A COLORS=(
    ["default"]="#2D3748:#6366F1"
    ["tech_saas"]="#1E293B:#0EA5E9"
    ["ecommerce"]="#DC2626:#EAB308"
    ["finance"]="#111827:#22C55E"
    ["health"]="#FFFFFF:#3B82F6"
    ["luxury"]="#000000:#D4AF37"
    ["education"]="#2563EB:#FBBF24"
    ["real_estate"]="#475569:#A855F7"
)

create_placeholder() {
    local industry=$1
    local colors=${COLORS[$industry]}
    local bg_color=$(echo $colors | cut -d: -f1)
    local accent_color=$(echo $colors | cut -d: -f2)
    local output_dir="$REF_DIR/$industry"
    local output_file="$output_dir/ref_01.png"

    mkdir -p "$output_dir"

    # Check if ImageMagick is available
    if command -v convert &> /dev/null; then
        echo "Creating $output_file with ImageMagick..."
        convert -size 1080x1080 \
            -background "$bg_color" \
            -fill white \
            -gravity north \
            -pointsize 80 \
            -font Helvetica-Bold \
            -annotate +0+200 "EXAMPLE HEADLINE" \
            -pointsize 40 \
            -font Helvetica \
            -annotate +0+500 "Sample layout reference" \
            -fill "$accent_color" \
            -draw "rectangle 340,750 740,850" \
            -fill white \
            -pointsize 50 \
            -font Helvetica-Bold \
            -annotate +0+800 "Click Here" \
            "$output_file"
    else
        # Fallback: create a simple colored image with sips
        echo "ImageMagick not found. Creating simple colored placeholder for $industry..."

        # Create a temporary solid color image
        python3 -c "
import sys
try:
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (1080, 1080), '$bg_color')
    draw = ImageDraw.Draw(img)
    # Simple centered text
    draw.rectangle([340, 400, 740, 680], fill='$accent_color')
    img.save('$output_file')
    print('Created: $output_file')
except ImportError:
    # Ultimate fallback: just create directory with info file
    with open('$output_dir/README.txt', 'w') as f:
        f.write('Please add a 1080x1080px reference banner image here.\\n')
        f.write('Name it ref_01.png, ref_02.png, etc.\\n')
    print('Created info file. Please add reference images manually.')
except Exception as e:
    print(f'Error: {e}', file=sys.stderr)
    sys.exit(1)
"
    fi
}

echo "Creating placeholder reference images..."
echo "Location: $REF_DIR"
echo ""

for industry in "${!COLORS[@]}"; do
    create_placeholder "$industry"
done

echo ""
echo "✅ Created placeholder references for ${#COLORS[@]} industries"
echo ""
echo "⚠️  IMPORTANT: Replace these placeholders with real high-quality banner images!"
echo "   Recommended sources:"
echo "   - Google Display Ads Gallery"
echo "   - Facebook/Instagram Ad Library"
echo "   - Pinterest Ad Examples"
