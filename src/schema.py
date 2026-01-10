"""
Data models for LP Banner Generator
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict
from datetime import datetime
import json


@dataclass
class LPData:
    """Landing page extracted data with comprehensive marketing and design information"""
    # Basic information
    url: str
    title: str
    description: str
    headings: List[str]
    cta_candidates: List[str]
    keywords: List[str]
    screenshot_path: str
    
    # Marketing intelligence (Phase 1 enhancement)
    industry: Optional[str] = None              # Industry category (Tech/SaaS, E-commerce, Finance, Health, Luxury, Creative)
    target_persona: Optional[str] = None        # Target audience persona
    price_tier: Optional[str] = None            # Price tier (high/mid/low/free)
    social_proof: Dict[str, str] = field(default_factory=dict)  # Social proof elements (users_count, satisfaction_rate, etc.)
    urgency_elements: List[str] = field(default_factory=list)   # Urgency keywords (limited, deadline, etc.)
    
    # Design intelligence (Phase 1 enhancement)
    brand_colors: List[str] = field(default_factory=list)       # Brand color palette (HEX codes)
    design_style: Optional[str] = None          # Design style (minimalist, bold, corporate, creative, luxury, casual)
    
    # Semantic analysis (Phase 1 enhancement)
    lp_summary: Optional[str] = None            # LP summary (100 chars max)
    competitive_advantage: Optional[str] = None # Unique selling proposition / competitive edge



@dataclass
class Concept:
    """Banner concept with copy elements"""
    concept_id: int
    angle: str
    target: str
    headline: str
    subcopy: str
    cta: str
    design_hint: str  # Background generation prompt (no text)
    score: Optional[float] = None  # For evaluation ranking


@dataclass
class BannerSpec:
    """Complete specification for a single banner"""
    run_id: str
    concept_id: int
    template_id: str
    size_key: str  # "1x1" / "9x16" / "4x5"
    width: int
    height: int
    headline: str
    subcopy: str
    cta: str
    bg_prompt: str
    bg_image_url: Optional[str] = None
    output_path: Optional[str] = None
    scores: Optional[Dict[str, int]] = None  # click_score, visual_score, message_score

    @property
    def total_score(self) -> Optional[int]:
        """Calculate total score from individual scores"""
        if not self.scores:
            return None
        return sum(self.scores.values())

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        data = asdict(self)
        data['total_score'] = self.total_score
        return data

    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


@dataclass
class RunMetadata:
    """Metadata for a single run"""
    run_id: str
    timestamp: str
    operator: str
    lp_url: str
    case_name: Optional[str] = None
    status: str = "pending"  # pending, processing, completed, failed
    error_message: Optional[str] = None

    @staticmethod
    def create(run_id: str, operator: str, lp_url: str, case_name: Optional[str] = None) -> 'RunMetadata':
        """Create new run metadata with current timestamp"""
        return RunMetadata(
            run_id=run_id,
            timestamp=datetime.now().isoformat(),
            operator=operator,
            lp_url=lp_url,
            case_name=case_name
        )


@dataclass
class LayoutRules:
    """Layout rules for a template at specific size"""
    headline_font_size: int
    headline_max_chars: int
    subcopy_font_size: int
    subcopy_max_chars: int
    cta_font_size: int
    cta_max_chars: int
    headline_position: Dict[str, int]  # top, left, width, height
    subcopy_position: Dict[str, int]
    cta_position: Dict[str, int]
    padding: int

    @staticmethod
    def from_dict(data: dict) -> 'LayoutRules':
        """Create from dictionary"""
        return LayoutRules(**data)


@dataclass
class TemplateConfig:
    """Template configuration with layout rules for all sizes"""
    template_id: str
    name: str
    description: str
    html_file: str
    layout_1x1: LayoutRules
    layout_9x16: LayoutRules
    layout_4x5: LayoutRules

    def get_layout(self, size_key: str) -> LayoutRules:
        """Get layout rules for specific size"""
        if size_key == "1x1":
            return self.layout_1x1
        elif size_key == "9x16":
            return self.layout_9x16
        elif size_key == "4x5":
            return self.layout_4x5
        else:
            raise ValueError(f"Invalid size_key: {size_key}")


# Size configurations
SIZES = {
    "1x1": (1080, 1080),
    "9x16": (1080, 1920),
    "4x5": (1080, 1350),
}

# Default text limits (can be overridden in settings)
DEFAULT_TEXT_LIMITS = {
    "headline": 18,
    "subcopy": 30,
    "cta": 8,
}
