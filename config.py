"""
Config — all app constants, colors, fonts, and paths live here.
"""

import os
from pathlib import Path

# App identity
APP_NAME = "StudyScan"
APP_VERSION = "1.0.0"

# Window defaults
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 850
MIN_WINDOW_WIDTH = 1000
MIN_WINDOW_HEIGHT = 650

# File paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "studyscan.db"
ATTACHMENTS_DIR = DATA_DIR / "attachments"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"

# Tesseract OCR install path (Windows default)
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR"

# Groq API key for AI features
GROK_API_KEY = "YOUR_GROK_API_KEY_HERE"

# Active theme tracking
CURRENT_THEME_MODE = "dark"
CURRENT_THEME_BRAND = "oceanic"

# Brand color palettes
class Brands:
    OCEANIC = {
        "primary": "#1E3A8A",    # Deep Blue
        "accent": "#14B8A6",     # Teal
        "accent_hover": "#0F766E"
    }
    ROYALTY = {
        "primary": "#312E81",    # Indigo
        "accent": "#14B8A6",     # Teal
        "accent_hover": "#0F766E"
    }
    MIDNIGHT = {
        "primary": "#1F2937",    # Charcoal
        "accent": "#F59E0B",     # Amber
        "accent_hover": "#D97706"
    }

# Shared neutral colors for both themes
class Neutrals:
    # Dark mode
    DARK_BG_PRIMARY = "#0F172A"
    DARK_BG_SECONDARY = "#1E293B"
    DARK_BG_TERTIARY = "#334155"
    DARK_SURFACE = "#111827"
    DARK_BORDER = "#374151"
    DARK_TEXT_PRIMARY = "#F8FAFC"
    DARK_TEXT_SECONDARY = "#94A3B8"
    DARK_TEXT_MUTED = "#64748B"
    
    # Light mode — uses blue-gray tint for depth instead of flat white
    LIGHT_BG_PRIMARY = "#F0F4F8"      # Cooler off-white — distinct from pure white
    LIGHT_BG_SECONDARY = "#FFFFFF"    # Pure white for inputs/cards
    LIGHT_BG_TERTIARY = "#E2E8F0"     # Stronger hover/selection contrast
    LIGHT_SURFACE = "#FFFFFF"         # White card surfaces
    LIGHT_SIDEBAR = "#E8EDF4"         # Distinct sidebar tone
    LIGHT_BORDER = "#CBD5E1"          # Visible border separation
    LIGHT_TEXT_PRIMARY = "#0F172A"    # Near-black for readability
    LIGHT_TEXT_SECONDARY = "#475569"  # Medium gray
    LIGHT_TEXT_MUTED = "#94A3B8"      # Soft muted
    
    # Status colors — deeper tones for light, brighter for dark
    LIGHT_SUCCESS = "#059669"   # Deeper emerald for white bg
    LIGHT_WARNING = "#D97706"   # Deeper amber
    LIGHT_ERROR = "#DC2626"     # Deeper red
    LIGHT_INFO = "#2563EB"      # Vivid blue
    DARK_SUCCESS = "#10B981"    # Bright emerald for dark bg
    DARK_WARNING = "#F59E0B"    # Bright amber
    DARK_ERROR = "#EF4444"      # Bright red
    DARK_INFO = "#3B82F6"       # Bright blue
    
    # Light mode accents — need to pop against white
    LIGHT_ACCENT_PRIMARY = "#2563EB"     # Vivid blue
    LIGHT_ACCENT_SECONDARY = "#0EA5E9"   # Sky blue
    LIGHT_ACCENT_HOVER = "#1D4ED8"       # Deep blue hover

# Dynamic colors — values are (light, dark) tuples so CTk handles theme switching
class Colors:
    # Brand accent changes with selected brand, so we rebuild tuples in set_theme()
    
    # Defaults (Oceanic brand)
    _primary = Brands.OCEANIC["primary"]
    _accent = Brands.OCEANIC["accent"]
    _accent_hover = Brands.OCEANIC["accent_hover"]
    
    # Backgrounds
    BG_PRIMARY = (Neutrals.LIGHT_BG_PRIMARY, Neutrals.DARK_BG_PRIMARY)
    BG_SECONDARY = (Neutrals.LIGHT_BG_SECONDARY, Neutrals.DARK_BG_SECONDARY)
    BG_TERTIARY = (Neutrals.LIGHT_BG_TERTIARY, Neutrals.DARK_BG_TERTIARY)
    SIDEBAR = (Neutrals.LIGHT_SIDEBAR, Neutrals.DARK_SURFACE)
    CARD = (Neutrals.LIGHT_SURFACE, Neutrals.DARK_SURFACE)
    
    # Borders
    BORDER = (Neutrals.LIGHT_BORDER, Neutrals.DARK_BORDER)
    BORDER_LIGHT = (Neutrals.LIGHT_BORDER, Neutrals.DARK_BORDER)
    
    # Text
    TEXT_PRIMARY = (Neutrals.LIGHT_TEXT_PRIMARY, Neutrals.DARK_TEXT_PRIMARY)
    TEXT_SECONDARY = (Neutrals.LIGHT_TEXT_SECONDARY, Neutrals.DARK_TEXT_SECONDARY)
    TEXT_MUTED = (Neutrals.LIGHT_TEXT_MUTED, Neutrals.DARK_TEXT_MUTED)
    
    # Status
    SUCCESS = (Neutrals.LIGHT_SUCCESS, Neutrals.DARK_SUCCESS)
    WARNING = (Neutrals.LIGHT_WARNING, Neutrals.DARK_WARNING)
    ERROR = (Neutrals.LIGHT_ERROR, Neutrals.DARK_ERROR)
    INFO = (Neutrals.LIGHT_INFO, Neutrals.DARK_INFO)
    
    # Accent colors — light uses vivid blue, dark uses brand color
    ACCENT_PRIMARY = (Neutrals.LIGHT_ACCENT_PRIMARY, _primary)
    ACCENT_SECONDARY = (Neutrals.LIGHT_ACCENT_SECONDARY, _accent)
    ACCENT_HOVER = (Neutrals.LIGHT_ACCENT_HOVER, _accent_hover)

def set_theme(mode: str = None, brand: str = None):
    """Switch theme mode and/or brand palette."""
    global CURRENT_THEME_MODE, CURRENT_THEME_BRAND
    
    if mode:
        CURRENT_THEME_MODE = mode
    
    if brand:
        CURRENT_THEME_BRAND = brand
        
    # Look up the selected brand palette
    brand_colors = getattr(Brands, CURRENT_THEME_BRAND.upper(), Brands.OCEANIC)
    
    # Rebuild accent tuples: light gets vivid blue, dark gets brand color
    Colors.ACCENT_PRIMARY = (Neutrals.LIGHT_ACCENT_PRIMARY, brand_colors["primary"])
    Colors.ACCENT_SECONDARY = (Neutrals.LIGHT_ACCENT_SECONDARY, brand_colors["accent"])
    Colors.ACCENT_HOVER = (Neutrals.LIGHT_ACCENT_HOVER, brand_colors["accent_hover"])

def get_logo_path() -> str:
    """Pick the right logo file for current theme."""
    # Light mode has a separate logo variant
    suffix = "_light" if CURRENT_THEME_MODE == "light" else ""
    return str(BASE_DIR / "src" / "media" / f"StudyScan_Logo{suffix}.png")

# Fonts and sizes
class Fonts:
    FAMILY = "Inter"
    FALLBACK = "Segoe UI"
    
    # Font sizes
    SIZE_HEADER_1 = 28
    SIZE_HEADER_2 = 24
    SIZE_HEADER_3 = 20
    SIZE_BODY = 14
    SIZE_SMALL = 12
    SIZE_CAPTION = 11

# Spacing and layout dimensions (8pt grid)
class Dimens:
    # Padding
    PAD_XS = 4      # 0.5x
    PAD = 8         # 1x
    PAD_MD = 16     # 2x
    PAD_LG = 24     # 3x
    PAD_XL = 32     # 4x
    PAD_2XL = 48    # 6x
    
    # Common component sizes
    RADIUS_BTN = 6
    RADIUS_CARD = 12
    RADIUS_INPUT = 8
    
    HEIGHT_BTN = 36
    HEIGHT_INPUT = 36
    
    WIDTH_SIDEBAR = 240
    WIDTH_SIDEBAR_COLLAPSED = 60

def get_logo_path() -> str:
    """Pick logo variant for current theme."""
    if CURRENT_THEME == "light":
        return str(BASE_DIR / "src" / "media" / "StudyScan_Logo_light.png")
    return str(BASE_DIR / "src" / "media" / "StudyScan_Logo.png")

# Font config (duplicate — kept for backward compat)
class Fonts:
    FAMILY = "Segoe UI"
    
    # Font sizes
    SIZE_HEADER_1 = 32
    SIZE_HEADER_2 = 24
    SIZE_HEADER_3 = 20
    SIZE_BODY = 14
    SIZE_SMALL = 12
    SIZE_CAPTION = 11

# Sidebar nav items
NAV_ITEMS = [
    {"id": "dashboard", "label": "Dashboard", "icon": ""},
    {"id": "library", "label": "Library", "icon": ""},
    {"id": "subjects", "label": "Subjects", "icon": ""},
    {"id": "quizzes", "label": "Quizzes", "icon": ""},
    {"id": "flashcards", "label": "Flashcards", "icon": ""},
    {"id": "revision", "label": "Revision", "icon": ""},
    {"id": "progress", "label": "Progress", "icon": ""},
    {"id": "insights", "label": "Insights", "icon": ""},
    {"id": "help", "label": "Help & Support", "icon": ""},
    {"id": "settings", "label": "Settings", "icon": ""},
]

# Color picker options for subjects
SUBJECT_COLORS = [
    "#ef4444",  # Red
    "#f97316",  # Orange
    "#f59e0b",  # Amber
    "#84cc16",  # Lime
    "#22c55e",  # Green
    "#14b8a6",  # Teal
    "#06b6d4",  # Cyan
    "#3b82f6",  # Blue
    "#6366f1",  # Indigo
    "#8b5cf6",  # Violet
    "#a855f7",  # Purple
    "#ec4899",  # Pink
]
