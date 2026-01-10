---
name: streamlit-ui-design
description: Apply professional design principles to Streamlit applications - create polished, branded UIs that escape generic AI aesthetics
---

# Streamlit UI Design

## Overview

This skill transforms Streamlit apps from generic AI-generated interfaces into polished, branded experiences using custom CSS, thoughtful color schemes, and professional typography.

**Announce at start:** "I'm using the streamlit-ui-design skill to create a professional Streamlit UI."

## Core Streamlit Design Patterns

### Custom CSS Injection

Streamlit allows custom CSS via `st.markdown()` with `unsafe_allow_html=True`:

```python
def apply_custom_css():
    st.markdown("""
    <style>
    /* Import custom fonts */
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;700&family=Space+Grotesk:wght@400;700&display=swap');
    
    /* Global styles */
    .stApp {
        background: linear-gradient(135deg, #1e3a8a 0%, #3730a3 100%);
        font-family: 'Space Grotesk', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        color: #ffffff;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        transition: transform 0.2s;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
    }
    </style>
    """, unsafe_allow_html=True)
```

### Typography Guidelines

**Avoid Generic Streamlit Fonts:**
- Default system fonts
- Plain sans-serif

**Recommended Google Fonts:**
```python
FONT_COMBINATIONS = {
    "tech": {
        "heading": "JetBrains Mono",
        "body": "IBM Plex Sans"
    },
    "creative": {
        "heading": "Playfair Display",
        "body": "Source Sans 3"
    },
    "professional": {
        "heading": "Crimson Pro",
        "body": "Inter"  # Only acceptable when paired with unique heading
    }
}
```

### Color Schemes

**Avoid:**
- Default Streamlit salmon (#FF4B4B)
- Plain white backgrounds
- Low-contrast grays

**Branded Color System:**

```python
BRAND_COLORS = {
    "primary": "#1e3a8a",      # Deep blue
    "secondary": "#10b981",    # Emerald green
    "accent": "#f59e0b",       # Amber
    "background": "#0f172a",   # Dark slate
    "surface": "#1e293b",      # Lighter slate
    "text": "#f1f5f9",         # Off-white
    "text_muted": "#94a3b8"    # Slate gray
}

def apply_brand_colors():
    st.markdown(f"""
    <style>
    :root {{
        --primary: {BRAND_COLORS['primary']};
        --secondary: {BRAND_COLORS['secondary']};
        --accent: {BRAND_COLORS['accent']};
    }}
    </style>
    """, unsafe_allow_html=True)
```

### Layout Composition

**Streamlit-Specific Best Practices:**

```python
# Use columns for visual balance
col1, col2, col3 = st.columns([2, 1, 2])  # Golden ratio

with col1:
    st.header("Main Content")
    
with col2:
    st.empty()  # Spacer for breathing room
    
with col3:
    st.metric("KPI", "1,234", "+12%")

# Containers for grouped content
with st.container():
    st.markdown("### Feature Section")
    # Related content
```

### Component Customization

**Custom Buttons:**
```python
def custom_button(label, key=None, use_primary=True):
    color = BRAND_COLORS['primary'] if use_primary else BRAND_COLORS['secondary']
    
    st.markdown(f"""
    <style>
    div[data-testid="stButton"][key="{key}"] > button {{
        background: {color};
        border-radius: 12px;
        padding: 16px 32px;
        font-size: 18px;
        font-weight: 600;
        border: none;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }}
    
    div[data-testid="stButton"][key="{key}"] > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.2);
    }}
    </style>
    """, unsafe_allow_html=True)
    
    return st.button(label, key=key)
```

**Custom Metrics:**
```python
def custom_metric(label, value, delta=None):
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {BRAND_COLORS['surface']} 0%, {BRAND_COLORS['background']} 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid {BRAND_COLORS['accent']};
    ">
        <p style="color: {BRAND_COLORS['text_muted']}; font-size: 14px; margin: 0;">{label}</p>
        <h2 style="color: {BRAND_COLORS['text']}; margin: 8px 0;">{value}</h2>
        {f'<p style="color: {BRAND_COLORS['secondary']}; font-size: 12px; margin: 0;">{delta}</p>' if delta else ''}
    </div>
    """, unsafe_allow_html=True)
```

### Motion & Interactions

**CSS Animations:**
```python
def add_animations():
    st.markdown("""
    <style>
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .stApp > header,
    .stApp > div > div {
        animation: fadeInUp 0.6s ease-out;
    }
    
    .stButton > button {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    </style>
    """, unsafe_allow_html=True)
```

### Background Styling

**Avoid:**
- Plain white (#FFFFFF)
- Flat light gray (#F5F5F5)

**Prefer:**
```python
BACKGROUND_STYLES = {
    "gradient": """
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    """,
    "dark_gradient": """
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    """,
    "pattern": """
        background-color: #1e293b;
        background-image: 
            linear-gradient(30deg, #1e3a8a 12%, transparent 12.5%, transparent 87%, #1e3a8a 87.5%, #1e3a8a),
            linear-gradient(150deg, #1e3a8a 12%, transparent 12.5%, transparent 87%, #1e3a8a 87.5%, #1e3a8a);
        background-size: 20px 20px;
    """
}
```

## LP Banner Generator Specific

### Main App Layout

```python
def setup_app_layout():
    # Page config
    st.set_page_config(
        page_title="LP Banner Generator",
        page_icon="🎨",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    apply_custom_css()
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 40px 0;">
        <h1 style="font-size: 48px; font-weight: 900; 
                   background: linear-gradient(90deg, #10b981, #3b82f6);
                   -webkit-background-clip: text;
                   -webkit-text-fill-color: transparent;">
            🎨 LP Banner Generator
        </h1>
        <p style="font-size: 18px; color: #94a3b8;">
            AI-powered banner creation with professional design
        </p>
    </div>
    """, unsafe_allow_html=True)
```

### Input Form Styling

```python
def styled_input_section():
    st.markdown("### 📝 Input Details")
    
    with st.form("banner_config"):
        url = st.text_input(
            "LP URL",
            placeholder="https://example.com/landing-page"
        )
        
        size = st.selectbox(
            "Banner Size",
            ["1080x1080", "1080x1920", "1080x1350"]
        )
        
        submitted = custom_button("Generate Banners", key="generate")
        
    return url, size, submitted
```

### Results Display

```python
def display_banner_results(banners):
    st.markdown("### 🎨 Generated Banners")
    
    # Grid layout
    cols = st.columns(3)
    
    for idx, banner in enumerate(banners):
        with cols[idx % 3]:
            st.image(banner.path, use_column_width=True)
            
            # Custom metric card
            custom_metric(
                f"Banner {idx + 1}",
                f"Score: {banner.score}/10",
                f"+{banner.improvement}%"
            )
            
            # Download button
            with open(banner.path, "rb") as f:
                st.download_button(
                    "⬇️ Download",
                    f,
                    file_name=f"banner_{idx + 1}.png",
                    key=f"download_{idx}"
                )
```

## Quality Checklist

- [ ] Custom fonts loaded (not default system fonts)
- [ ] Brand colors defined and applied consistently
- [ ] Background has depth (gradient/pattern)
- [ ] Buttons have hover effects
- [ ] Layout uses columns for visual balance
- [ ] Animations are subtle and performant
- [ ] Mobile-responsive (Streamlit handles this mostly)
- [ ] High contrast for readability
- [ ] Professional spacing and padding

## Integration Points

This skill should activate when:
1. Creating new Streamlit UI components
2. Styling forms or input sections
3. Displaying results or metrics
4. Setting up app layout and navigation

## Key Principles Summary

| Principle | Streamlit Implementation |
|-----------|-------------------------|
| **Typography** | Google Fonts via @import in st.markdown() |
| **Colors** | CSS variables in :root |
| **Layout** | st.columns() with golden ratio |
| **Components** | Custom HTML in st.markdown() |
| **Animations** | CSS transitions and @keyframes |
| **Backgrounds** | Gradients in .stApp class |
