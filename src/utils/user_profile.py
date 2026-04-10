"""
User profile — reads and writes the profile JSON file.
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any

# Where the profile lives on disk
PROFILE_PATH = Path(__file__).parent.parent.parent / "data" / "user_profile.json"

# Default profile
DEFAULT_PROFILE = {
    "username": "",
    "education_level": "",
    "profile_picture": ""
}

# Dropdown options for education level
EDUCATION_LEVELS = [
    "Elementary School",
    "Middle School", 
    "O/L (Ordinary Level)",
    "A/L (Advanced Level)",
    "Undergraduate",
    "Postgraduate",
    "Professional"
]


def get_profile() -> Dict[str, Any]:
    """Load profile from disk. Fills in defaults for missing keys."""
    try:
        if PROFILE_PATH.exists():
            with open(PROFILE_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Merge so new keys get their defaults
                return {**DEFAULT_PROFILE, **data}
    except Exception as e:
        print(f"Error loading profile: {e}")
    
    return DEFAULT_PROFILE.copy()


def save_profile(profile: Dict[str, Any]) -> bool:
    """Write profile data to disk."""
    try:
        # Create data/ if it doesn't exist yet
        PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        with open(PROFILE_PATH, 'w', encoding='utf-8') as f:
            json.dump(profile, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving profile: {e}")
        return False


def get_username() -> str:
    """Shortcut to grab the username."""
    profile = get_profile()
    return profile.get("username", "")


def get_education_level() -> str:
    """Shortcut to grab the education level."""
    profile = get_profile()
    return profile.get("education_level", "")


def get_profile_picture() -> str:
    """Shortcut to grab the profile picture path."""
    profile = get_profile()
    return profile.get("profile_picture", "")
