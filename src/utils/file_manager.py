"""
File storage — saves attachments, makes thumbnails, reads PDFs/DOCX/PPTX.
"""

import os
import shutil
import uuid
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime
from PIL import Image

# Config paths
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import ATTACHMENTS_DIR, DATA_DIR

# Thumbnails directory
THUMBNAILS_DIR = DATA_DIR / "thumbnails"

# File type whitelist
SUPPORTED_IMAGES = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tiff'}
SUPPORTED_DOCUMENTS = {'.pdf', '.txt', '.md', '.docx', '.pptx'}
SUPPORTED_ALL = SUPPORTED_IMAGES | SUPPORTED_DOCUMENTS

# Thumbnail max dimensions
THUMBNAIL_SIZE = (300, 300)


class FileManager:
    """Saves files to the data/ folder, creates thumbnails, reads documents."""
    
    def __init__(self):
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Make sure the storage directories exist."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
        THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)
    
    def is_supported_file(self, file_path: str) -> bool:
        """Is this file type one we can handle?"""
        ext = Path(file_path).suffix.lower()
        return ext in SUPPORTED_ALL
    
    def is_image_file(self, file_path: str) -> bool:
        """Is this an image file?"""
        ext = Path(file_path).suffix.lower()
        return ext in SUPPORTED_IMAGES
    
    def get_file_type(self, file_path: str) -> str:
        """Classify a file by extension."""
        ext = Path(file_path).suffix.lower()
        if ext in SUPPORTED_IMAGES:
            return "image"
        elif ext == '.pdf':
            return "pdf"
        elif ext == '.docx':
            return "docx"
        elif ext == '.pptx':
            return "pptx"
        elif ext in {'.txt', '.md'}:
            return "text"
        return "unknown"
    
    def save_file(self, source_path: str, note_id: Optional[int] = None) -> str:
        """Copy a file into our attachments folder with a unique name."""
        source = Path(source_path)
        
        if not source.exists():
            raise FileNotFoundError(f"Source file not found: {source_path}")
        
        # Name files uniquely to avoid collisions
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        extension = source.suffix.lower()
        
        if note_id:
            new_filename = f"note_{note_id}_{timestamp}_{unique_id}{extension}"
        else:
            new_filename = f"file_{timestamp}_{unique_id}{extension}"
        
        destination = ATTACHMENTS_DIR / new_filename
        
        # Copy (not move) so the original stays untouched
        shutil.copy2(source_path, destination)
        
        return str(destination)
    
    def create_thumbnail(self, image_path: str, note_id: Optional[int] = None) -> Optional[str]:
        """Shrink an image for preview display. Returns thumbnail path or None."""
        try:
            source = Path(image_path)
            if not source.exists():
                return None
            
            # Only images get thumbnails
            if not self.is_image_file(image_path):
                return None
            
            # Unique thumbnail filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            
            if note_id:
                thumb_filename = f"thumb_{note_id}_{unique_id}.png"
            else:
                thumb_filename = f"thumb_{timestamp}_{unique_id}.png"
            
            thumb_path = THUMBNAILS_DIR / thumb_filename
            
            # Create thumbnail
            with Image.open(image_path) as img:
                # Handle transparency — paste onto white background
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Create a white background
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Create thumbnail
                img.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
                img.save(thumb_path, "PNG", quality=85)
            
            return str(thumb_path)
            
        except Exception as e:
            print(f"Error creating thumbnail: {e}")
            return None
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file, but only if it's in our managed directories."""
        path = Path(file_path)
        
        if path.exists() and (str(ATTACHMENTS_DIR) in str(path) or str(THUMBNAILS_DIR) in str(path)):
            path.unlink()
            return True
        return False
    
    def get_file_path(self, relative_path: str) -> Optional[Path]:
        """Resolve a relative path to an absolute one."""
        path = Path(relative_path)
        
        if path.is_absolute():
            return path if path.exists() else None
        
        full_path = ATTACHMENTS_DIR / relative_path
        return full_path if full_path.exists() else None
    
    def list_attachments(self) -> list:
        """List all saved attachments."""
        if not ATTACHMENTS_DIR.exists():
            return []
        
        files = []
        for file_path in ATTACHMENTS_DIR.iterdir():
            if file_path.is_file():
                files.append({
                    'name': file_path.name,
                    'path': str(file_path),
                    'size': file_path.stat().st_size,
                    'type': self.get_file_type(str(file_path)),
                    'modified': datetime.fromtimestamp(file_path.stat().st_mtime)
                })
        
        return sorted(files, key=lambda x: x['modified'], reverse=True)
    
    def get_storage_stats(self) -> dict:
        """How much disk space attachments are using."""
        total_size = 0
        file_count = 0
        
        for directory in [ATTACHMENTS_DIR, THUMBNAILS_DIR]:
            if directory.exists():
                for file_path in directory.rglob("*"):
                    if file_path.is_file():
                        total_size += file_path.stat().st_size
                        file_count += 1
        
        return {
            'total_files': file_count,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2)
        }
    
    def cleanup_orphaned_files(self, valid_paths: list, valid_thumbnails: list = None) -> int:
        """Delete files that aren't linked to any note. Returns count removed."""
        deleted = 0
        
        valid_set = set(valid_paths)
        thumb_set = set(valid_thumbnails) if valid_thumbnails else set()
        
        # Clean up attachments
        if ATTACHMENTS_DIR.exists():
            for file_path in ATTACHMENTS_DIR.iterdir():
                if file_path.is_file() and str(file_path) not in valid_set:
                    file_path.unlink()
                    deleted += 1
        
        # Clean up thumbnails
        if THUMBNAILS_DIR.exists() and valid_thumbnails is not None:
            for file_path in THUMBNAILS_DIR.iterdir():
                if file_path.is_file() and str(file_path) not in thumb_set:
                    file_path.unlink()
                    deleted += 1
        
        return deleted
    
    def read_text_file(self, file_path: str) -> Tuple[bool, str]:
        """Read a text file, trying several encodings."""
        try:
            path = Path(file_path)
            if not path.exists():
                return False, "File not found"
            
            # Try different encodings
            for encoding in ['utf-8', 'utf-16', 'latin-1']:
                try:
                    content = path.read_text(encoding=encoding)
                    return True, content
                except UnicodeDecodeError:
                    continue
            
            return False, "Unable to decode file"
            
        except Exception as e:
            return False, str(e)
    
    def read_pdf_file(self, file_path: str) -> Tuple[bool, str]:
        """Extract text from a PDF. Tries PyPDF2 first, then pdfplumber."""
        path = Path(file_path)
        if not path.exists():
            return False, "File not found"
        
        if path.suffix.lower() != '.pdf':
            return False, "Not a PDF file"
        
        # Try PyPDF2, fall back to pdfplumber if it gets very little text
        text_content = self._extract_with_pypdf2(file_path)
        
        # pdfplumber handles complex layouts better
        if len(text_content) < 500:
            plumber_text = self._extract_with_pdfplumber(file_path)
            if len(plumber_text) > len(text_content):
                text_content = plumber_text
        
        if not text_content.strip():
            return True, "(No text could be extracted from this PDF)"
        
        return True, text_content
    
    def _extract_with_pypdf2(self, file_path: str) -> str:
        """Try extracting PDF text with PyPDF2."""
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(file_path)
            text_parts = []
            
            for page_num, page in enumerate(reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        text_parts.append(f"--- Page {page_num + 1} ---\n{page_text}")
                except Exception as e:
                    text_parts.append(f"--- Page {page_num + 1} --- (Error: {e})")
            
            return "\n\n".join(text_parts)
            
        except ImportError:
            return ""
        except Exception as e:
            return ""
    
    def _extract_with_pdfplumber(self, file_path: str) -> str:
        """Try extracting PDF text with pdfplumber (handles tables better)."""
        try:
            import pdfplumber
            
            text_parts = []
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text and page_text.strip():
                            text_parts.append(f"--- Page {page_num + 1} ---\n{page_text}")
                    except Exception as e:
                        text_parts.append(f"--- Page {page_num + 1} --- (Error: {e})")
            
            return "\n\n".join(text_parts)
            
        except ImportError:
            return ""
        except Exception as e:
            return ""
    
    def read_docx_file(self, file_path: str) -> Tuple[bool, str]:
        """Pull text from a .docx, keeping headings and bullets."""
        try:
            from docx import Document
            from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
            
            path = Path(file_path)
            if not path.exists():
                return False, "File not found"
            
            if path.suffix.lower() != '.docx':
                return False, "Not a Word document"
            
            doc = Document(file_path)
            content_parts = []
            
            for para in doc.paragraphs:
                text = para.text.strip()
                if not text:
                    continue
                
                # Turn Word heading styles into markdown-style headings
                if para.style.name.startswith('Heading'):
                    level = para.style.name[-1] if para.style.name[-1].isdigit() else '1'
                    prefix = '#' * int(level)
                    content_parts.append(f"{prefix} {text}")
                else:
                    # Detect list items
                    if para.style.name in ['List Bullet', 'List Number'] or text.startswith(('•', '-', '*', '1.', '2.')):
                        content_parts.append(f"  • {text}")
                    else:
                        content_parts.append(text)
            
            if not content_parts:
                return True, "(No text could be extracted from this document)"
            
            return True, "\n\n".join(content_parts)
            
        except ImportError:
            return False, "python-docx not installed. Run: pip install python-docx"
        except Exception as e:
            return False, f"Word document read error: {str(e)}"
    
    def read_pptx_file(self, file_path: str) -> Tuple[bool, str]:
        """Pull text from a .pptx, slide by slide."""
        try:
            from pptx import Presentation
            
            path = Path(file_path)
            if not path.exists():
                return False, "File not found"
            
            if path.suffix.lower() != '.pptx':
                return False, "Not a PowerPoint file"
            
            prs = Presentation(file_path)
            content_parts = []
            
            for slide_num, slide in enumerate(prs.slides, 1):
                slide_text = []
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_text.append(shape.text.strip())
                
                if slide_text:
                    content_parts.append(f"--- Slide {slide_num} ---\n" + "\n".join(slide_text))
            
            if not content_parts:
                return True, "(No text could be extracted from this presentation)"
            
            return True, "\n\n".join(content_parts)
            
        except ImportError:
            return False, "python-pptx not installed. Run: pip install python-pptx"
        except Exception as e:
            return False, f"PowerPoint read error: {str(e)}"


# Reuse one instance
_file_manager: Optional[FileManager] = None

def get_file_manager() -> FileManager:
    """Get the shared FileManager instance."""
    global _file_manager
    if _file_manager is None:
        _file_manager = FileManager()
    return _file_manager


