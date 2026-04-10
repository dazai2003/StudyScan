"""
Error handling — logs errors to file and shows user-friendly messages.
"""

import logging
import traceback
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable
from tkinter import messagebox


# Log file setup
LOG_DIR = Path(__file__).parent.parent.parent / "data" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "error.log"

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger("StudyScan")


class ErrorHandler:
    """Catches errors, logs them, and shows a clean message to the user."""
    
    # User-friendly messages for each error category
    ERROR_MESSAGES = {
        "file_not_found": "The file could not be found. Please check the path and try again.",
        "file_access": "Unable to access the file. Please check permissions.",
        "file_corrupt": "The file appears to be corrupted or in an unsupported format.",
        "ai_request": "AI service is temporarily unavailable. Please try again later.",
        "ai_timeout": "The AI request took too long. Please try with shorter content.",
        "database": "A database error occurred. Your data is safe, please restart the app.",
        "network": "Network connection failed. Please check your internet connection.",
        "ocr": "Text extraction failed. Try a clearer image or different format.",
        "upload": "File upload failed. Please try again.",
        "unknown": "An unexpected error occurred. Please try again."
    }
    
    # Count errors so we can spot recurring issues
    _error_counts = {}
    
    @staticmethod
    def handle(
        error: Exception,
        error_type: str = "unknown",
        context: str = "",
        show_user: bool = True,
        fallback: Optional[Callable] = None
    ) -> Optional[any]:
        """Log the error, optionally notify the user, and run a fallback if given."""
        # Log the error
        ErrorHandler._log_error(error, error_type, context)
        
        # Track error count
        ErrorHandler._track_error(error_type)
        
        # Show user message if requested
        if show_user:
            ErrorHandler._show_user_message(error_type)
        
        # Execute fallback if provided
        if fallback:
            try:
                return fallback()
            except Exception as e:
                ErrorHandler._log_error(e, "fallback", "Fallback function failed")
        
        return None
    
    @staticmethod
    def _log_error(error: Exception, error_type: str, context: str):
        """Write error details to the log file."""
        error_info = f"""
Error Type: {error_type}
Context: {context}
Exception: {type(error).__name__}: {str(error)}
Traceback:
{traceback.format_exc()}
---
"""
        logger.error(error_info)
    
    @staticmethod
    def _track_error(error_type: str):
        """Increment error count for this type."""
        if error_type not in ErrorHandler._error_counts:
            ErrorHandler._error_counts[error_type] = 0
        ErrorHandler._error_counts[error_type] += 1
    
    @staticmethod
    def _show_user_message(error_type: str):
        """Show a non-scary error message to the user."""
        message = ErrorHandler.ERROR_MESSAGES.get(
            error_type, 
            ErrorHandler.ERROR_MESSAGES["unknown"]
        )
        
        try:
            messagebox.showerror("Error", message)
        except:
            # Fallback to console if messagebox isn't available
            print(f"Error: {message}")
    
    @staticmethod
    def get_error_stats() -> dict:
        """How many errors of each type we've seen."""
        return {
            "total_errors": sum(ErrorHandler._error_counts.values()),
            "by_type": ErrorHandler._error_counts.copy(),
            "log_file": str(LOG_FILE)
        }
    
    @staticmethod
    def clear_logs():
        """Wipe the log file and reset counters."""
        try:
            if LOG_FILE.exists():
                LOG_FILE.write_text("")
            ErrorHandler._error_counts = {}
        except:
            pass


def safe_execute(
    func: Callable,
    error_type: str = "unknown",
    context: str = "",
    show_user: bool = True,
    default=None
):
    """Run a function, catch errors, return a default if it fails."""
    try:
        return func()
    except Exception as e:
        ErrorHandler.handle(e, error_type, context, show_user)
        return default


# Short helpers for common cases
def log_error(error: Exception, context: str = ""):
    """Log an error without showing anything to the user."""
    ErrorHandler.handle(error, "unknown", context, show_user=False)


def show_error(message: str):
    """Pop up an error dialog."""
    try:
        messagebox.showerror("Error", message)
    except:
        print(f"Error: {message}")


def show_warning(message: str):
    """Pop up a warning dialog."""
    try:
        messagebox.showwarning("Warning", message)
    except:
        print(f"Warning: {message}")


def show_info(message: str):
    """Pop up an info dialog."""
    try:
        messagebox.showinfo("Info", message)
    except:
        print(f"Info: {message}")
