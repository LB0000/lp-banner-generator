"""
Banner specification management and template configurations
"""

import json
import logging
from pathlib import Path
from typing import List, Dict

from .schema import BannerSpec, Concept, LayoutRules, TemplateConfig, SIZES
from .utils import get_run_dir, ensure_dir
from .image_client import create_background_prompt

logger = logging.getLogger(__name__)


# Template configurations
TEMPLATE_CONFIGS = {
    "T01": {
        "name": "見出し強調",
        "description": "上に大見出し、中央ビジュアル、下CTA",
        "html_file": "t01.html",
        "layout_1x1": {
            "headline_font_size": 48,
            "headline_max_chars": 18,
            "subcopy_font_size": 24,
            "subcopy_max_chars": 30,
            "cta_font_size": 28,
            "cta_max_chars": 8,
            "headline_position": {"top": 40, "left": 40, "width": 1000, "height": 150},
            "subcopy_position": {"top": 800, "left": 40, "width": 1000, "height": 100},
            "cta_position": {"top": 940, "left": 340, "width": 400, "height": 80},
            "padding": 40
        },
        "layout_9x16": {
            "headline_font_size": 52,
            "headline_max_chars": 18,
            "subcopy_font_size": 26,
            "subcopy_max_chars": 30,
            "cta_font_size": 30,
            "cta_max_chars": 8,
            "headline_position": {"top": 60, "left": 40, "width": 1000, "height": 180},
            "subcopy_position": {"top": 1600, "left": 40, "width": 1000, "height": 120},
            "cta_position": {"top": 1780, "left": 340, "width": 400, "height": 90},
            "padding": 40
        },
        "layout_4x5": {
            "headline_font_size": 50,
            "headline_max_chars": 18,
            "subcopy_font_size": 25,
            "subcopy_max_chars": 30,
            "cta_font_size": 29,
            "cta_max_chars": 8,
            "headline_position": {"top": 50, "left": 40, "width": 1000, "height": 160},
            "subcopy_position": {"top": 1120, "left": 40, "width": 1000, "height": 110},
            "cta_position": {"top": 1270, "left": 340, "width": 400, "height": 85},
            "padding": 40
        }
    },
    "T02": {
        "name": "数字・実績強調",
        "description": "数字帯＋見出し",
        "html_file": "t02.html",
        "layout_1x1": {
            "headline_font_size": 44,
            "headline_max_chars": 18,
            "subcopy_font_size": 22,
            "subcopy_max_chars": 30,
            "cta_font_size": 26,
            "cta_max_chars": 8,
            "headline_position": {"top": 50, "left": 40, "width": 1000, "height": 140},
            "subcopy_position": {"top": 220, "left": 40, "width": 1000, "height": 90},
            "cta_position": {"top": 940, "left": 340, "width": 400, "height": 80},
            "padding": 40
        },
        "layout_9x16": {
            "headline_font_size": 48,
            "headline_max_chars": 18,
            "subcopy_font_size": 24,
            "subcopy_max_chars": 30,
            "cta_font_size": 28,
            "cta_max_chars": 8,
            "headline_position": {"top": 70, "left": 40, "width": 1000, "height": 160},
            "subcopy_position": {"top": 260, "left": 40, "width": 1000, "height": 100},
            "cta_position": {"top": 1780, "left": 340, "width": 400, "height": 90},
            "padding": 40
        },
        "layout_4x5": {
            "headline_font_size": 46,
            "headline_max_chars": 18,
            "subcopy_font_size": 23,
            "subcopy_max_chars": 30,
            "cta_font_size": 27,
            "cta_max_chars": 8,
            "headline_position": {"top": 60, "left": 40, "width": 1000, "height": 150},
            "subcopy_position": {"top": 240, "left": 40, "width": 1000, "height": 95},
            "cta_position": {"top": 1270, "left": 340, "width": 400, "height": 85},
            "padding": 40
        }
    },
    "T03": {
        "name": "悩み→解決",
        "description": "左上悩み、右下解決",
        "html_file": "t03.html",
        "layout_1x1": {
            "headline_font_size": 40,
            "headline_max_chars": 18,
            "subcopy_font_size": 24,
            "subcopy_max_chars": 30,
            "cta_font_size": 28,
            "cta_max_chars": 8,
            "headline_position": {"top": 50, "left": 40, "width": 500, "height": 130},
            "subcopy_position": {"top": 550, "left": 540, "width": 500, "height": 100},
            "cta_position": {"top": 940, "left": 340, "width": 400, "height": 80},
            "padding": 40
        },
        "layout_9x16": {
            "headline_font_size": 44,
            "headline_max_chars": 18,
            "subcopy_font_size": 26,
            "subcopy_max_chars": 30,
            "cta_font_size": 30,
            "cta_max_chars": 8,
            "headline_position": {"top": 70, "left": 40, "width": 1000, "height": 150},
            "subcopy_position": {"top": 900, "left": 40, "width": 1000, "height": 110},
            "cta_position": {"top": 1780, "left": 340, "width": 400, "height": 90},
            "padding": 40
        },
        "layout_4x5": {
            "headline_font_size": 42,
            "headline_max_chars": 18,
            "subcopy_font_size": 25,
            "subcopy_max_chars": 30,
            "cta_font_size": 29,
            "cta_max_chars": 8,
            "headline_position": {"top": 60, "left": 40, "width": 1000, "height": 140},
            "subcopy_position": {"top": 680, "left": 40, "width": 1000, "height": 105},
            "cta_position": {"top": 1270, "left": 340, "width": 400, "height": 85},
            "padding": 40
        }
    },
    "T04": {
        "name": "CTA強調",
        "description": "CTA大きめ、余白多め",
        "html_file": "t04.html",
        "layout_1x1": {
            "headline_font_size": 46,
            "headline_max_chars": 18,
            "subcopy_font_size": 22,
            "subcopy_max_chars": 30,
            "cta_font_size": 32,
            "cta_max_chars": 8,
            "headline_position": {"top": 60, "left": 60, "width": 960, "height": 140},
            "subcopy_position": {"top": 780, "left": 60, "width": 960, "height": 90},
            "cta_position": {"top": 920, "left": 290, "width": 500, "height": 100},
            "padding": 60
        },
        "layout_9x16": {
            "headline_font_size": 50,
            "headline_max_chars": 18,
            "subcopy_font_size": 24,
            "subcopy_max_chars": 30,
            "cta_font_size": 36,
            "cta_max_chars": 8,
            "headline_position": {"top": 80, "left": 60, "width": 960, "height": 160},
            "subcopy_position": {"top": 1560, "left": 60, "width": 960, "height": 100},
            "cta_position": {"top": 1740, "left": 290, "width": 500, "height": 120},
            "padding": 60
        },
        "layout_4x5": {
            "headline_font_size": 48,
            "headline_max_chars": 18,
            "subcopy_font_size": 23,
            "subcopy_max_chars": 30,
            "cta_font_size": 34,
            "cta_max_chars": 8,
            "headline_position": {"top": 70, "left": 60, "width": 960, "height": 150},
            "subcopy_position": {"top": 1100, "left": 60, "width": 960, "height": 95},
            "cta_position": {"top": 1240, "left": 290, "width": 500, "height": 110},
            "padding": 60
        }
    },
    "T05": {
        "name": "シンプル",
        "description": "文字少、写真大",
        "html_file": "t05.html",
        "layout_1x1": {
            "headline_font_size": 52,
            "headline_max_chars": 14,
            "subcopy_font_size": 20,
            "subcopy_max_chars": 25,
            "cta_font_size": 26,
            "cta_max_chars": 8,
            "headline_position": {"top": 80, "left": 80, "width": 920, "height": 150},
            "subcopy_position": {"top": 820, "left": 80, "width": 920, "height": 80},
            "cta_position": {"top": 940, "left": 340, "width": 400, "height": 80},
            "padding": 80
        },
        "layout_9x16": {
            "headline_font_size": 56,
            "headline_max_chars": 14,
            "subcopy_font_size": 22,
            "subcopy_max_chars": 25,
            "cta_font_size": 28,
            "cta_max_chars": 8,
            "headline_position": {"top": 100, "left": 80, "width": 920, "height": 170},
            "subcopy_position": {"top": 1620, "left": 80, "width": 920, "height": 90},
            "cta_position": {"top": 1780, "left": 340, "width": 400, "height": 90},
            "padding": 80
        },
        "layout_4x5": {
            "headline_font_size": 54,
            "headline_max_chars": 14,
            "subcopy_font_size": 21,
            "subcopy_max_chars": 25,
            "cta_font_size": 27,
            "cta_max_chars": 8,
            "headline_position": {"top": 90, "left": 80, "width": 920, "height": 160},
            "subcopy_position": {"top": 1140, "left": 80, "width": 920, "height": 85},
            "cta_position": {"top": 1270, "left": 340, "width": 400, "height": 85},
            "padding": 80
        }
    },
}

# Generate remaining templates (T06-T10) with variations
for i in range(6, 11):
    tid = f"T{i:02d}"
    base = TEMPLATE_CONFIGS["T01"].copy()
    TEMPLATE_CONFIGS[tid] = {
        "name": f"テンプレート{i}",
        "description": f"デザインバリエーション{i}",
        "html_file": f"t{i:02d}.html",
        "layout_1x1": base["layout_1x1"].copy(),
        "layout_9x16": base["layout_9x16"].copy(),
        "layout_4x5": base["layout_4x5"].copy(),
    }


def load_template_config(template_id: str) -> TemplateConfig:
    """Load template configuration"""
    if template_id not in TEMPLATE_CONFIGS:
        raise ValueError(f"Unknown template_id: {template_id}")

    config_data = TEMPLATE_CONFIGS[template_id]

    return TemplateConfig(
        template_id=template_id,
        name=config_data["name"],
        description=config_data["description"],
        html_file=config_data["html_file"],
        layout_1x1=LayoutRules(**config_data["layout_1x1"]),
        layout_9x16=LayoutRules(**config_data["layout_9x16"]),
        layout_4x5=LayoutRules(**config_data["layout_4x5"])
    )


def generate_banner_specs(
    run_id: str,
    concepts: List[Concept],
    template_ids: List[str] = None
) -> List[BannerSpec]:
    """
    Generate banner specifications for all concept × template combinations

    Args:
        run_id: Run ID
        concepts: List of concepts
        template_ids: List of template IDs to use (default: auto-selected based on concept count)

    Returns:
        List of ~10 BannerSpec objects (1080x1080 only)
        - 1 concept: uses all 10 templates (T01-T10)
        - 2 concepts: uses 5 templates each (T01-T05 for C1, T06-T10 for C2)
        - 10 concepts: uses 1 template each (T01 for C1, T02 for C2, etc.)
        - Other: distributes templates evenly
    """
    if template_ids is None:
        # Auto-select templates based on number of concepts
        num_concepts = len(concepts)
        all_templates = [f"T{i:02d}" for i in range(1, 11)]

        if num_concepts == 1:
            # Use all 10 templates for single concept
            template_ids = all_templates
        elif num_concepts == 2:
            # Split templates: 5 per concept
            template_ids = all_templates  # Will be split below
        elif num_concepts == 10:
            # Use 1 template per concept (perfect match)
            template_ids = all_templates  # Will be paired 1:1 below
        else:
            # Distribute evenly (3-9 concepts)
            templates_per_concept = max(1, 10 // num_concepts)
            template_ids = all_templates[:templates_per_concept * num_concepts]

    logger.info(f"Generating specs: {len(concepts)} concepts × templates")

    specs = []
    num_concepts = len(concepts)

    # Special handling for 10 concepts: 1 template per concept
    if num_concepts == 10:
        for i, concept in enumerate(concepts):
            template_id = template_ids[i]
            template = load_template_config(template_id)
            layout = template.get_layout("1x1")
            width, height = SIZES["1x1"]

            # Create background prompt with aspect ratio optimization
            bg_prompt = create_background_prompt(concept.design_hint, aspect_ratio="1:1")

            spec = BannerSpec(
                run_id=run_id,
                concept_id=concept.concept_id,
                template_id=template_id,
                size_key="1x1",
                width=width,
                height=height,
                headline=concept.headline,
                subcopy=concept.subcopy,
                cta=concept.cta,
                bg_prompt=bg_prompt
            )

            specs.append(spec)
    # Special handling for 2 concepts: split templates 5-5
    elif num_concepts == 2:
        for i, concept in enumerate(concepts):
            # C1 gets T01-T05, C2 gets T06-T10
            start_idx = i * 5
            end_idx = start_idx + 5
            concept_templates = template_ids[start_idx:end_idx]

            for template_id in concept_templates:
                template = load_template_config(template_id)
                layout = template.get_layout("1x1")
                width, height = SIZES["1x1"]

                # Create background prompt with aspect ratio optimization
                bg_prompt = create_background_prompt(concept.design_hint, aspect_ratio="1:1")

                spec = BannerSpec(
                    run_id=run_id,
                    concept_id=concept.concept_id,
                    template_id=template_id,
                    size_key="1x1",
                    width=width,
                    height=height,
                    headline=concept.headline,
                    subcopy=concept.subcopy,
                    cta=concept.cta,
                    bg_prompt=bg_prompt
                )

                specs.append(spec)
    else:
        # For 1 concept or 3+ concepts: use all selected templates for each concept
        for concept in concepts:
            for template_id in template_ids:
                template = load_template_config(template_id)
                layout = template.get_layout("1x1")
                width, height = SIZES["1x1"]

                # Create background prompt with aspect ratio optimization
                bg_prompt = create_background_prompt(concept.design_hint, aspect_ratio="1:1")

                spec = BannerSpec(
                    run_id=run_id,
                    concept_id=concept.concept_id,
                    template_id=template_id,
                    size_key="1x1",
                    width=width,
                    height=height,
                    headline=concept.headline,
                    subcopy=concept.subcopy,
                    cta=concept.cta,
                    bg_prompt=bg_prompt
                )

                specs.append(spec)

    logger.info(f"Generated {len(specs)} banner specs")
    return specs


def generate_vertical_specs(
    original_spec: BannerSpec,
    size_keys: List[str]
) -> List[BannerSpec]:
    """
    Generate vertical banner specifications from original 1x1 spec

    Args:
        original_spec: Original 1080x1080 banner spec
        size_keys: List of size keys to generate (e.g., ["9x16", "4x5"])

    Returns:
        List of vertical BannerSpec objects
    """
    if original_spec.size_key != "1x1":
        raise ValueError("Can only generate vertical specs from 1x1 specs")

    specs = []

    for size_key in size_keys:
        if size_key not in ["9x16", "4x5"]:
            logger.warning(f"Invalid size_key for vertical: {size_key}, skipping")
            continue

        width, height = SIZES[size_key]

        spec = BannerSpec(
            run_id=original_spec.run_id,
            concept_id=original_spec.concept_id,
            template_id=original_spec.template_id,
            size_key=size_key,
            width=width,
            height=height,
            headline=original_spec.headline,
            subcopy=original_spec.subcopy,
            cta=original_spec.cta,
            bg_prompt=original_spec.bg_prompt,
            bg_image_url=None  # Will be generated from original bg
        )

        specs.append(spec)

    return specs


def save_banner_spec(spec: BannerSpec) -> Path:
    """
    Save banner spec to JSON file

    Args:
        spec: BannerSpec to save

    Returns:
        Path to saved file
    """
    run_dir = get_run_dir(spec.run_id)
    spec_dir = ensure_dir(run_dir / "spec")

    filename = f"C{spec.concept_id:02d}_{spec.template_id}_{spec.width}x{spec.height}.json"
    filepath = spec_dir / filename

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(spec.to_json())

    return filepath


def load_banner_spec(filepath: Path) -> BannerSpec:
    """Load banner spec from JSON file"""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    return BannerSpec(**data)
