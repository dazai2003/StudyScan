"""
OCR — extracts text from images using Tesseract.
Runs multiple passes with different preprocessing to get the best result.
"""

import os
from pathlib import Path
from typing import Optional, Tuple, Dict
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    np = None

# OpenCV is optional but gives much better preprocessing
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("[!] OpenCV not available - using basic preprocessing")

# Spell checker helps fix common OCR mistakes
try:
    from spellchecker import SpellChecker
    SPELLCHECK_AVAILABLE = True
except ImportError:
    SPELLCHECK_AVAILABLE = False

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import TESSERACT_PATH


class OCRManager:
    """Multi-pass OCR with image cleanup and spell correction."""
    
    def __init__(self):
        self._tesseract_available = False
        self._spell_checker = SpellChecker() if SPELLCHECK_AVAILABLE else None
        self._setup_tesseract()
    
    def _setup_tesseract(self):
        """Find Tesseract on disk and set it up."""
        tesseract_exe = Path(TESSERACT_PATH) / "tesseract.exe"
        
        if tesseract_exe.exists():
            try:
                import pytesseract
                pytesseract.pytesseract.tesseract_cmd = str(tesseract_exe)
                self._tesseract_available = True
                print(f"[OK] Tesseract OCR found at {TESSERACT_PATH}")
            except ImportError:
                print("[!] pytesseract not installed")
                self._tesseract_available = False
        else:
            print(f"[!] Tesseract not found at {TESSERACT_PATH}")
            self._tesseract_available = False
    
    @property
    def is_available(self) -> bool:
        """Is Tesseract installed and working?"""
        return self._tesseract_available

    def _pil_to_cv2(self, pil_image: Image.Image) -> np.ndarray:
        """PIL Image -> OpenCV numpy array."""
        if pil_image.mode == 'RGB':
            return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        elif pil_image.mode == 'L':
            return np.array(pil_image)
        else:
            return cv2.cvtColor(np.array(pil_image.convert('RGB')), cv2.COLOR_RGB2BGR)

    def _cv2_to_pil(self, cv2_image: np.ndarray) -> Image.Image:
        """OpenCV numpy array -> PIL Image."""
        if len(cv2_image.shape) == 2:  # Grayscale
            return Image.fromarray(cv2_image)
        else:
            return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))

    def _deskew_image(self, gray: np.ndarray) -> np.ndarray:
        """Straighten tilted text by detecting line angles."""
        # Find edges, then look for straight lines
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # Look for horizontal lines to determine skew angle
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100,
                                 minLineLength=100, maxLineGap=10)
        
        if lines is None or len(lines) == 0:
            return gray
        
        # Average the angles of detected lines
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if x2 - x1 != 0:
                angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
                # Only horizontal-ish lines matter
                if abs(angle) < 45:
                    angles.append(angle)
        
        if not angles:
            return gray
        
        # Median is more stable than average for angle detection
        median_angle = np.median(angles)
        
        # Skip if angle is too small or too extreme
        if abs(median_angle) < 0.5 or abs(median_angle) > 15:
            return gray
        
        # Rotate to straighten
        h, w = gray.shape[:2]
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
        rotated = cv2.warpAffine(gray, rotation_matrix, (w, h),
                                  borderMode=cv2.BORDER_REPLICATE)
        
        return rotated

    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Clean up an image before OCR: grayscale, upscale, deskew, denoise, binarize."""
        if CV2_AVAILABLE:
            return self._preprocess_with_opencv(image)
        else:
            return self._preprocess_basic(image)

    def _preprocess_with_opencv(self, image: Image.Image) -> Image.Image:
        """Full preprocessing pipeline using OpenCV."""
        # Convert to OpenCV format
        cv_img = self._pil_to_cv2(image)
        
        # Grayscale
        if len(cv_img.shape) == 3:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        else:
            gray = cv_img
        
        # Small images give bad OCR — scale up
        h, w = gray.shape
        if w < 1000:
            scale = 1500 / w
            gray = cv2.resize(gray, None, fx=scale, fy=scale,
                             interpolation=cv2.INTER_CUBIC)
        
        # Fix tilted text
        gray = self._deskew_image(gray)
        
        # Remove speckles with morphological open (erode then dilate)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        gray = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
        
        # Fill small gaps with close (dilate then erode)
        gray = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        
        # Convert to black-and-white for cleaner OCR
        binary = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            blockSize=15,
            C=10
        )
        
        # Convert back to PIL
        return self._cv2_to_pil(binary)

    def _preprocess_basic(self, image: Image.Image) -> Image.Image:
        """Simpler preprocessing when OpenCV isn't available."""
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)
        
        # Reduce noise with median filter
        image = image.filter(ImageFilter.MedianFilter(size=3))
        
        # Sharpen
        image = image.filter(ImageFilter.SHARPEN)
        
        # Auto-level (normalize histogram)
        image = ImageOps.autocontrast(image, cutoff=2)
        
        return image
    
    def extract_text(self, image_path: str, lang: str = "eng") -> Tuple[bool, str]:
        """OCR an image file. Tries multiple settings and picks the best result."""
        if not self._tesseract_available:
            return False, "Tesseract OCR is not available. Please install it."
        
        path = Path(image_path)
        if not path.exists():
            return False, f"Image file not found: {image_path}"
        
        valid_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp'}
        if path.suffix.lower() not in valid_extensions:
            return False, f"Unsupported image format: {path.suffix}"
        
        try:
            image = Image.open(image_path)
            return self._multi_pass_ocr(image, lang)
        except Exception as e:
            return False, f"OCR error: {str(e)}"
    
    def _multi_pass_ocr(self, image: Image.Image, lang: str = "eng") -> Tuple[bool, str]:
        """Run OCR multiple times with different settings, return the best result."""
        import pytesseract
        
        results = []
        
        # OEM 3 = LSTM only (best quality)
        base_config = '--oem 3'
        
        # Pass 1: Raw image, auto page segmentation
        try:
            if image.mode != 'RGB':
                img_rgb = image.convert('RGB')
            else:
                img_rgb = image
            
            text1 = pytesseract.image_to_string(img_rgb, lang=lang, config=f'{base_config} --psm 3')
            conf1 = self._get_confidence(img_rgb, lang)
            results.append((text1.strip(), conf1, "original"))
        except:
            pass
        
        # Pass 2: Cleaned-up image
        try:
            preprocessed = self.preprocess_image(image)
            text2 = pytesseract.image_to_string(preprocessed, lang=lang, config=f'{base_config} --psm 3')
            conf2 = self._get_confidence(preprocessed, lang)
            results.append((text2.strip(), conf2, "preprocessed"))
        except:
            pass
        
        # Pass 3: Block mode — works well for structured layouts
        try:
            preprocessed = self.preprocess_image(image)
            text3 = pytesseract.image_to_string(preprocessed, lang=lang, config=f'{base_config} --psm 6')
            conf3 = self._get_confidence(preprocessed, lang, psm=6)
            results.append((text3.strip(), conf3, "block_mode"))
        except:
            pass
        
        # Pass 4: Sparse mode — good for scattered text
        try:
            preprocessed = self.preprocess_image(image)
            text4 = pytesseract.image_to_string(preprocessed, lang=lang, config=f'{base_config} --psm 11')
            conf4 = self._get_confidence(preprocessed, lang, psm=11)
            results.append((text4.strip(), conf4, "sparse_mode"))
        except:
            pass
        
        # Pass 5: Single column — good for handwriting
        try:
            preprocessed = self.preprocess_image(image)
            text5 = pytesseract.image_to_string(preprocessed, lang=lang, config=f'{base_config} --psm 4')
            conf5 = self._get_confidence(preprocessed, lang, psm=4)
            results.append((text5.strip(), conf5, "single_column"))
        except:
            pass
        
        if not results:
            return True, "(No text detected in image)"
        
        # Pick the result with highest confidence
        best_result = max(results, key=lambda x: (x[1], len(x[0])))
        
        text = best_result[0]
        if not text:
            return True, "(No text detected in image)"
        
        # Clean up common OCR artifacts
        text = self._post_process(text)
        
        return True, text
    
    def _post_process(self, text: str) -> str:
        """Fix common OCR mistakes (letter/number mix-ups, spacing, etc)."""
        import re
        
        # Common OCR confusions — regex pattern -> fix
        fixes = [
            # Letters vs digits
            (r'(?<=[a-zA-Z])0(?=[a-zA-Z])', 'o'),  # 0 between letters -> o
            (r'(?<=[a-zA-Z])1(?=[a-zA-Z])', 'l'),  # 1 between letters -> l
            
            # Character sequences that OCR often mangles
            (r'rn(?=[a-z])', 'm'),  # rn at start of word often is m
            (r'(?<=[a-z])rn', 'm'),  # rn in middle often is m
            (r'(?<=[a-z])vv', 'w'),  # vv often is w
            
            # Words OCR commonly gets wrong
            (r'\btne\b', 'the'),
            (r'\bTne\b', 'The'),
            (r'\bwnat\b', 'what'),
            (r'\bWnat\b', 'What'),
            (r'\btnat\b', 'that'),
            (r'\bTnat\b', 'That'),
            (r'\bwitn\b', 'with'),
            (r'\bWithn\b', 'With'),
            
            # Collapse extra whitespace
            (r'  +', ' '),  # Multiple spaces to single
            (r'\n\n\n+', '\n\n'),  # Multiple newlines to double
        ]
        
        for pattern, replacement in fixes:
            text = re.sub(pattern, replacement, text)
        
        # Spell check as a final cleanup pass
        if self._spell_checker and SPELLCHECK_AVAILABLE:
            text = self._apply_spell_check(text)
        
        # Clean up edges
        text = text.strip()
        
        return text
    
    def _apply_spell_check(self, text: str) -> str:
        """Try to correct misspelled words from OCR output."""
        words = text.split()
        corrected_words = []
        
        for word in words:
            # Don't touch short words, numbers, or punctuation
            clean_word = ''.join(c for c in word if c.isalpha())
            if len(clean_word) < 3 or not clean_word.isalpha():
                corrected_words.append(word)
                continue
            
            # Try to fix misspelled words
            if clean_word.lower() not in self._spell_checker:
                correction = self._spell_checker.correction(clean_word.lower())
                if correction and correction != clean_word.lower():
                    # Keep the original capitalization pattern
                    if clean_word.isupper():
                        correction = correction.upper()
                    elif clean_word[0].isupper():
                        correction = correction.capitalize()
                    
                    # Keep any surrounding punctuation
                    prefix = ''
                    suffix = ''
                    for c in word:
                        if not c.isalpha():
                            prefix += c
                        else:
                            break
                    for c in reversed(word):
                        if not c.isalpha():
                            suffix = c + suffix
                        else:
                            break
                    
                    corrected_words.append(prefix + correction + suffix)
                else:
                    corrected_words.append(word)
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)
    
    def _get_confidence(self, image: Image.Image, lang: str, psm: int = 3) -> float:
        """Average confidence score from Tesseract."""
        try:
            import pytesseract
            
            data = pytesseract.image_to_data(image, lang=lang, 
                                              config=f'--psm {psm}',
                                              output_type=pytesseract.Output.DICT)
            
            confidences = [int(c) for c in data['conf'] if int(c) > 0]
            if confidences:
                return sum(confidences) / len(confidences)
            return 0.0
        except:
            return 0.0
    
    def extract_text_from_image_object(self, image: Image.Image, lang: str = "eng") -> Tuple[bool, str]:
        """OCR a PIL Image object directly."""
        if not self._tesseract_available:
            return False, "Tesseract OCR is not available."
        
        try:
            return self._multi_pass_ocr(image, lang)
        except Exception as e:
            return False, f"OCR error: {str(e)}"
    
    def extract_with_confidence(self, image_path: str, lang: str = "eng") -> Dict:
        """OCR with detailed confidence info returned."""
        if not self._tesseract_available:
            return {"success": False, "error": "OCR not available", "confidence": 0}
        
        try:
            image = Image.open(image_path)
            preprocessed = self.preprocess_image(image)
            
            import pytesseract
            
            # Get per-word confidence data
            data = pytesseract.image_to_data(preprocessed, lang=lang, 
                                              config='--psm 3',
                                              output_type=pytesseract.Output.DICT)
            
            # Build text and collect confidence scores
            text_parts = []
            confidences = []
            
            for i, word in enumerate(data['text']):
                if word.strip():
                    text_parts.append(word)
                    conf = int(data['conf'][i])
                    if conf > 0:
                        confidences.append(conf)
            
            text = ' '.join(text_parts)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                "success": True,
                "text": text,
                "confidence": round(avg_confidence, 1),
                "word_count": len(text_parts),
                "preprocessing": "enhanced"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e), "confidence": 0}
    
    def get_supported_languages(self) -> list:
        """What languages does Tesseract have installed?"""
        if not self._tesseract_available:
            return ["eng"]
        
        try:
            import pytesseract
            langs = pytesseract.get_languages()
            return langs if langs else ["eng"]
        except:
            return ["eng"]


# Reuse one instance
_ocr_manager: Optional[OCRManager] = None

def get_ocr_manager() -> OCRManager:
    """Get the shared OCR manager."""
    global _ocr_manager
    if _ocr_manager is None:
        _ocr_manager = OCRManager()
    return _ocr_manager
