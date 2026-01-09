"""
Utility functions
"""

import os
import re
import uuid
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse


def generate_run_id() -> str:
    """Generate unique run ID"""
    return str(uuid.uuid4())


def validate_url(url: str) -> bool:
    """Validate URL format"""
    if not url or not url.strip():
        return False

    try:
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except Exception:
        return False


def sanitize_filename(text: str, max_length: int = 50) -> str:
    """Sanitize text for use in filename"""
    # Remove or replace invalid characters
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    # Replace spaces with underscores
    text = text.replace(' ', '_')
    # Limit length
    if len(text) > max_length:
        text = text[:max_length]
    return text


def ensure_dir(path: Path) -> Path:
    """Ensure directory exists"""
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_run_dir(run_id: str, base_dir: Optional[Path] = None) -> Path:
    """Get run directory path"""
    if base_dir is None:
        base_dir = Path(__file__).parent.parent / "assets" / "runs"

    run_dir = base_dir / run_id
    ensure_dir(run_dir)
    return run_dir


def get_banner_filename(concept_id: int, template_id: str, width: int, height: int) -> str:
    """Generate banner filename"""
    return f"C{concept_id:02d}_{template_id}_{width}x{height}.png"


def load_env() -> None:
    """Load environment variables from .env file"""
    from dotenv import load_dotenv

    # Try to load from .env file
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)


def get_required_env(key: str) -> str:
    """Get required environment variable or raise error"""
    # Try Streamlit secrets first (for Streamlit Cloud)
    try:
        import streamlit as st
        if hasattr(st, 'secrets') and key in st.secrets:
            return st.secrets[key]
    except (ImportError, FileNotFoundError, KeyError):
        pass

    # Fall back to environment variable
    value = os.getenv(key)
    if not value:
        raise ValueError(f"Required environment variable not set: {key}")
    return value


def get_optional_env(key: str, default: str = "") -> str:
    """Get optional environment variable with default"""
    # Try Streamlit secrets first (for Streamlit Cloud)
    try:
        import streamlit as st
        if hasattr(st, 'secrets') and key in st.secrets:
            return st.secrets[key]
    except (ImportError, FileNotFoundError, KeyError):
        pass

    # Fall back to environment variable
    return os.getenv(key, default)


def truncate_text(text: str, max_chars: int) -> str:
    """Truncate text to max characters (for display)"""
    if len(text) <= max_chars:
        return text
    return text[:max_chars - 3] + "..."


def count_japanese_chars(text: str) -> int:
    """Count Japanese characters (full-width counts as 1)"""
    # Simple implementation: just count all characters
    # More sophisticated version could differentiate half/full width
    return len(text)
