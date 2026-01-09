# Banner Templates

This directory contains HTML/CSS templates for banner designs.

## Note

The actual templates (t01.html - t10.html) are not needed as separate files in the current implementation. The `renderer.py` module generates HTML programmatically based on template configurations defined in `banner_specs.py`.

Each template (T01-T10) has:
- Layout rules for 3 sizes (1x1, 9x16, 4x5)
- Font sizes, text limits, and positioning
- Design characteristics (headline emphasis, CTA prominence, etc.)

The HTML structure is created dynamically with:
- Background image from fal.ai
- Text overlays positioned according to layout rules
- Responsive sizing for different aspect ratios

## Template Types

1. **T01** - 見出し強調: Large headline at top
2. **T02** - 数字・実績強調: Numbers and achievements
3. **T03** - 悩み→解決: Problem-solution layout
4. **T04** - CTA強調: Prominent call-to-action
5. **T05** - シンプル: Simple design with large photo
6. **T06-T10** - Design variations

## Customization

To customize templates, modify the `TEMPLATE_CONFIGS` dictionary in [src/banner_specs.py](../src/banner_specs.py).
