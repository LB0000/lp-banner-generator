---
name: banner-design-expertise
description: Professional banner design guidance - generates high-quality, brand-aligned banner designs that avoid generic AI aesthetics
---

# Banner Design Expertise

## Overview

This skill provides professional design guidance for generating banner advertisements. It helps avoid common AI-generated design pitfalls (Inter font, purple gradients, generic layouts) and creates memorable, brand-aligned visuals.

**Announce at start:** "I'm using the banner-design-expertise skill to create professional banner designs."

## Core Principles

### Typography Excellence

**Avoid Generic Fonts:**
❌ Inter, Roboto, Open Sans, Lato, Arial
✅ JetBrains Mono, Fira Code, Space Grotesk, Playfair Display, Crimson Pro, IBM Plex family, Source Sans 3, Bricolage Grotesque

**Font Weight Contrast:**
- Use extreme contrasts: 100/200 paired with 800/900
- Avoid middle weights (400, 600)
- Create visual hierarchy through bold contrasts

**Font Sizing:**
- Use 3x size jumps (not 1.5x)
- Example: Headline 72px → Subcopy 24px → CTA 18px

### Color Strategy

**Avoid:**
❌ Purple gradients (default AI choice)
❌ Evenly distributed neutral palettes
❌ Safe, corporate blues and grays

**Prefer:**
✅ Dominant brand color + sharp accent
✅ High contrast combinations
✅ Context-specific palettes:
  - Tech/SaaS: Deep blues (#1A365D) + Electric cyan (#00D9FF)
  - Luxury: Deep burgundy (#5C0A0A) + Gold (#FFD700)
  - Eco/Health: Forest green (#1D4E2A) + Bright lime (#BFFF00)
  - Creative: Bold magenta (#D946EF) + Vibrant orange (#FF6B35)

### Layout & Composition

**Rule of Thirds:**
- Place CTA at 1/3 or 2/3 positions
- Avoid center-heavy layouts

**Visual Hierarchy:**
1. Headline (largest, boldest)
2. Visual hook (image/illustration)
3. Subcopy (supporting info)
4. CTA (clear, actionable)

**White Space:**
- Generous padding (minimum 40px)
- Breathing room around text
- Avoid cramming elements

### Background Design

**Avoid:**
❌ Solid white backgrounds
❌ Flat light gray (#F5F5F5)
❌ Generic gradients

**Prefer:**
✅ Layered gradients: `linear-gradient(135deg, #667eea 0%, #764ba2 100%)`
✅ Geometric patterns (subtle, not overwhelming)
✅ Contextual textures (noise, grain for depth)
✅ Asymmetric color blocks

### Animation & Motion (for dynamic banners)

**Micro-interactions:**
- CTA button hover: Scale(1.05) + Shadow increase
- Entry animation: Stagger elements (headline → subcopy → CTA)
- Avoid: Spinning, bouncing (unprofessional)

## Size-Specific Guidelines

### 1080x1080 (Square - Instagram)
- Center-focused composition
- Large headline: 48-60px
- CTA bottom-center
- Background: Full-bleed image/gradient

### 1080x1920 (Vertical - Instagram Story)
- Top: Brand logo/icon
- Middle: Headline + Image
- Bottom: CTA
- Use vertical rhythm

### 1080x1350 (Portrait - Instagram Feed)
- Golden ratio composition
- Headline top-third
- Image middle
- CTA bottom-third

## Industry-Specific Templates

### Tech/SaaS
```
Typography: IBM Plex Sans (900) + Fira Code (300)
Colors: #0F172A (deep slate) + #3B82F6 (bright blue)
Background: Subtle grid pattern + gradient overlay
CTA: "Start Free Trial" / "Get Started"
```

### E-commerce/Retail
```
Typography: Space Grotesk (700) + Source Sans 3 (400)
Colors: Brand primary + Urgency red (#EF4444)
Background: Product photo + soft vignette
CTA: "Shop Now" / "Limited Offer"
```

### Finance/Professional
```
Typography: Crimson Pro (600) + IBM Plex Sans (300)
Colors: Navy (#1E3A8A) + Trust green (#10B981)
Background: Clean gradient + subtle geometric shapes
CTA: "Learn More" / "Get Quote"
```

### Creative/Agency
```
Typography: Playfair Display (900) + Bricolage Grotesque (400)
Colors: Bold magenta (#D946EF) + Black (#000000)
Background: Abstract shapes + high contrast
CTA: "Explore" / "See Portfolio"
```

## Prompt Generation Guidelines

When generating image prompts for Gemini API:

**Good Prompt Structure:**
```
"Professional [industry] banner design, [dominant color] background with [accent color] accents, 
[font style] typography for headline, [composition style], 
[specific visual elements], high contrast, modern aesthetic, 
clean layout with generous white space, [mood/emotion]"
```

**Example:**
```
"Professional tech startup banner, deep navy blue (#0F172A) background with electric cyan (#00D9FF) gradient overlay,
bold sans-serif typography, rule of thirds composition with CTA in bottom-right,
abstract geometric shapes, high contrast, modern minimalist aesthetic,
clean layout with 60px padding, innovative and trustworthy mood"
```

**Avoid in Prompts:**
- "Using Inter font" → Specify unique fonts
- "Purple gradient" → Use brand-specific colors
- "Centered layout" → Specify composition rules
- "Professional" alone → Add specific visual details

## Quality Checklist

Before finalizing a banner design, verify:

- [ ] Font is NOT Inter/Roboto/Arial
- [ ] Color scheme avoids purple gradients
- [ ] Background has depth (gradient/pattern/texture)
- [ ] Typography uses extreme weight contrast
- [ ] Layout follows rule of thirds
- [ ] CTA is clear and actionable
- [ ] Visual hierarchy is obvious
- [ ] Brand identity is evident
- [ ] Size-appropriate padding
- [ ] High contrast for readability

## Integration with LP Banner Generator

When this skill is active during banner generation:

1. **Concept Phase**: Apply industry-specific templates to `design_hint`
2. **Prompt Generation**: Enhance background prompts with depth and color strategy
3. **Template Selection**: Recommend templates based on brand context
4. **Review Phase**: Validate against quality checklist

## Key Principles Summary

| Principle | Application |
|-----------|-------------|
| **Anti-generic** | Avoid Inter, purple, white backgrounds |
| **Bold contrast** | Font weights 100 vs 900, 3x size jumps |
| **Color strategy** | Dominant brand + sharp accent |
| **Depth** | Layered backgrounds, not flat |
| **Composition** | Rule of thirds, visual hierarchy |
| **Context-aware** | Industry-specific palettes |
