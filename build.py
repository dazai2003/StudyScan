"""
StudyScan — Professional EXE Builder
Creates a distributable Windows executable using PyInstaller.

Usage:
    python build.py          # Standard build
    python build.py --clean  # Clean previous build artifacts first
    python build.py --onefile # Single-file EXE (larger but portable)
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

# ──────────────────────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────────────────────

APP_NAME = "StudyScan"
APP_VERSION = "1.0.0"
ENTRY_POINT = "main.py"
ICON_PATH = os.path.join("src", "media", "StudyScan_Logo.ico")

# Project root (where this script lives)
PROJECT_ROOT = Path(__file__).parent.resolve()

# Python executable
PYTHON = sys.executable

# Detect customtkinter location for bundling
def find_package_path(package_name: str) -> str:
    """Find the install location of a Python package."""
    try:
        import importlib
        mod = importlib.import_module(package_name)
        return str(Path(mod.__file__).parent)
    except ImportError:
        print(f"[ERROR] Package '{package_name}' not found. Install it first.")
        sys.exit(1)

CTK_PATH = find_package_path("customtkinter")

# ──────────────────────────────────────────────────────────────
# Data files to bundle
# ──────────────────────────────────────────────────────────────

# Format: (source_path, destination_path_in_bundle)
DATA_FILES = [
    # CustomTkinter must be fully bundled (it has JSON themes, assets, etc.)
    (CTK_PATH, "customtkinter"),
    
    # App media (logos, icons)
    (str(PROJECT_ROOT / "src" / "media"), os.path.join("src", "media")),
    
    # Config file
    (str(PROJECT_ROOT / "config.py"), "."),
]

# Optionally bundle assets if directory exists
assets_dir = PROJECT_ROOT / "src" / "assets"
if assets_dir.exists():
    DATA_FILES.append((str(assets_dir), os.path.join("src", "assets")))

# ──────────────────────────────────────────────────────────────
# Hidden imports (modules PyInstaller can't auto-detect)
# ──────────────────────────────────────────────────────────────

HIDDEN_IMPORTS = [
    # PIL / Pillow
    "PIL",
    "PIL._tkinter_finder",
    "PIL.Image",
    "PIL.ImageTk",
    "PIL.ImageDraw",
    "PIL.ImageFont",
    "PIL.ImageFilter",
    "PIL.ImageOps",
    
    # Database
    "sqlite3",
    
    # Network
    "requests",
    "urllib3",
    "certifi",
    "charset_normalizer",
    "idna",
    
    # Standard library used by the app
    "json",
    "threading",
    "datetime",
    "pathlib",
    "hashlib",
    "base64",
    "io",
    "re",
    "math",
    "random",
    "time",
    "os",
    "sys",
    "shutil",
    "copy",
    "traceback",
    "typing",
    "tkinter",
    "tkinter.filedialog",
    "tkinter.messagebox",
    "tkinter.colorchooser",
    
    # CustomTkinter internals
    "customtkinter",
    
    # OCR (optional — app handles import errors gracefully)
    "pytesseract",
    
    # ctypes for Windows API
    "ctypes",
    "ctypes.wintypes",
    
    # All app modules (explicit enumeration for reliability)
    "src",
    "src.app",
    "src.database",
    "src.database.db_manager",
    "src.database.models",
    "src.ui",
    "src.ui.components",
    "src.ui.components.annotation_toolbar",
    "src.ui.components.batch_import_wizard",
    "src.ui.components.card",
    "src.ui.components.flashcard_panel",
    "src.ui.components.image_viewer_panel",
    "src.ui.components.modern_note_viewer",
    "src.ui.components.note_edit_dialog",
    "src.ui.components.note_viewer",
    "src.ui.components.practice_panel",
    "src.ui.components.profile_dialog",
    "src.ui.components.qa_panel",
    "src.ui.components.quiz_panel",
    "src.ui.components.side_navigation",
    "src.ui.components.state_viewer",
    "src.ui.components.summary_panel",
    "src.ui.components.top_bar",
    "src.ui.components.upload_dialog",
    "src.ui.screens",
    "src.ui.screens.dashboard",
    "src.ui.screens.flashcards",
    "src.ui.screens.help",
    "src.ui.screens.insights",
    "src.ui.screens.library",
    "src.ui.screens.notes",
    "src.ui.screens.progress",
    "src.ui.screens.quizzes",
    "src.ui.screens.revision",
    "src.ui.screens.settings",
    "src.ui.screens.subjects",
    "src.utils",
    "src.utils.ai_service",
    "src.utils.error_handler",
    "src.utils.file_manager",
    "src.utils.ocr_manager",
    "src.utils.study_tracker",
    "src.utils.user_profile",
    
    # Config module
    "config",
]

# ──────────────────────────────────────────────────────────────
# Excluded modules (bloat reducers — not needed at runtime)
# ──────────────────────────────────────────────────────────────

EXCLUDES = [
    "matplotlib",
    "pandas",
    "scipy",
    "notebook",
    "IPython",
    "jupyter",
    "test",
    "unittest",
    "pytest",
    "setuptools",
    "pip",
    "wheel",
    "distutils",
]

# ──────────────────────────────────────────────────────────────
# Build functions
# ──────────────────────────────────────────────────────────────

def clean_build():
    """Remove previous build artifacts."""
    dirs_to_clean = ["build", "dist", "__pycache__"]
    files_to_clean = [f"{APP_NAME}.spec"]
    
    for d in dirs_to_clean:
        path = PROJECT_ROOT / d
        if path.exists():
            print(f"  Removing {path}...")
            shutil.rmtree(path, ignore_errors=True)
    
    for f in files_to_clean:
        path = PROJECT_ROOT / f
        if path.exists():
            print(f"  Removing {path}...")
            path.unlink()


def create_version_info():
    """Create a Windows version info file for professional EXE metadata."""
    version_parts = APP_VERSION.split(".")
    while len(version_parts) < 4:
        version_parts.append("0")
    
    version_tuple = ", ".join(version_parts[:4])
    
    version_info = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=({version_tuple}),
    prodvers=({version_tuple}),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          u'040904B0',
          [
            StringStruct(u'CompanyName', u'StudyScan'),
            StringStruct(u'FileDescription', u'{APP_NAME} - Your Intelligent Study Companion'),
            StringStruct(u'FileVersion', u'{APP_VERSION}'),
            StringStruct(u'InternalName', u'{APP_NAME}'),
            StringStruct(u'LegalCopyright', u'© 2026 StudyScan. All rights reserved.'),
            StringStruct(u'OriginalFilename', u'{APP_NAME}.exe'),
            StringStruct(u'ProductName', u'{APP_NAME}'),
            StringStruct(u'ProductVersion', u'{APP_VERSION}'),
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
    version_file = PROJECT_ROOT / "version_info.py"
    version_file.write_text(version_info, encoding="utf-8")
    print(f"  Created version info: {version_file}")
    return str(version_file)


def build_exe(onefile: bool = False):
    """Build the EXE using PyInstaller."""
    
    print()
    print("=" * 60)
    print(f"  Building {APP_NAME} v{APP_VERSION}")
    print("=" * 60)
    print()
    
    # 1. Create version info for professional Windows EXE properties
    print("[1/4] Creating version metadata...")
    version_file = create_version_info()
    
    # 2. Construct PyInstaller command
    print("[2/4] Configuring PyInstaller...")
    
    cmd = [
        PYTHON, "-m", "PyInstaller",
        "--noconfirm",                    # Overwrite without asking
        "--clean",                        # Clean PyInstaller cache
        "--windowed",                     # No console window (GUI app)
        f"--name={APP_NAME}",             # Output name
        f"--icon={ICON_PATH}",            # App icon
        f"--version-file={version_file}", # Windows version metadata
    ]
    
    # One-file or one-directory mode
    if onefile:
        cmd.append("--onefile")
    else:
        cmd.append("--onedir")
    
    # Add data files
    separator = ";" if sys.platform == "win32" else ":"
    for src, dst in DATA_FILES:
        if os.path.exists(src):
            cmd.append(f"--add-data={src}{separator}{dst}")
        else:
            print(f"  [WARN] Data path not found, skipping: {src}")
    
    # Add hidden imports
    for imp in HIDDEN_IMPORTS:
        cmd.append(f"--hidden-import={imp}")
    
    # Add excludes
    for exc in EXCLUDES:
        cmd.append(f"--exclude-module={exc}")
    
    # Add paths for module resolution
    cmd.append(f"--paths={str(PROJECT_ROOT)}")
    
    # Entry point
    cmd.append(ENTRY_POINT)
    
    # 3. Run PyInstaller
    print("[3/4] Building executable (this may take a few minutes)...")
    print()
    
    result = subprocess.run(
        cmd,
        cwd=str(PROJECT_ROOT),
        capture_output=False,   # Show real-time output
    )
    
    if result.returncode != 0:
        print()
        print("=" * 60)
        print("  [ERROR] Build failed! Check the output above.")
        print("=" * 60)
        sys.exit(1)
    
    # 4. Post-build: Create data directory in output
    print()
    print("[4/4] Post-build setup...")
    
    if onefile:
        output_dir = PROJECT_ROOT / "dist"
    else:
        output_dir = PROJECT_ROOT / "dist" / APP_NAME
    
    # Create empty data directory for first-run
    data_dir = output_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "attachments").mkdir(exist_ok=True)
    (data_dir / "thumbnails").mkdir(exist_ok=True)
    print(f"  Created data directory: {data_dir}")
    
    # Clean up version info temp file
    try:
        Path(version_file).unlink()
    except:
        pass
    
    # Done
    print()
    print("=" * 60)
    print(f"  BUILD SUCCESSFUL!")
    print(f"  Output: {output_dir}")
    if onefile:
        exe_path = output_dir / f"{APP_NAME}.exe"
    else:
        exe_path = output_dir / f"{APP_NAME}.exe"
    print(f"  EXE: {exe_path}")
    
    # Show file size
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"  Size: {size_mb:.1f} MB")
    
    print("=" * 60)
    print()
    
    return str(exe_path)


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    args = sys.argv[1:]
    
    onefile = "--onefile" in args
    
    if "--clean" in args:
        print("[CLEAN] Removing previous build artifacts...")
        clean_build()
        print("[CLEAN] Done.")
        print()
    
    build_exe(onefile=onefile)
