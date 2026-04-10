# StudyScan

StudyScan is an intelligent, cross-platform study companion application designed to streamline learning and revision. It features a modern, theme-aware GUI (supporting both Dark and Light modes with dynamic brand accents) and utilizes Tesseract OCR and AI-powered insights (via Groq API) to enhance the learning experience.

## Features

- **Dashboard & Library**: Organize your study materials cleanly.
- **Subjects Management**: Track different subjects with customizable color tags and categories.
- **Quizzes & Flashcards**: Active recall tools built in for effective memorization.
- **Revision & Progress Tracking**: Keep track of what needs to be reviewed and see your progress over time.
- **Smart Data Extraction**: Integrated with Tesseract OCR to read text from uploaded attachments and notes.
- **AI Integration**: Built-in AI features via Groq API to generate insights or summarize subjects.
- **Local Database**: All user data, including notes and media, are stored securely on your local machine using SQLite.

## Prerequisites

- **Python 3.8+**
- **Tesseract-OCR**: Ensure Tesseract is installed and available on your system. 
  - *Windows*: By default, the app expects Tesseract at `C:\Program Files\Tesseract-OCR`.
- **Groq API Key**: Need a valid Groq API key for AI features.

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/dazai2003/StudyScan.git
   cd StudyScan
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python main.py
   ```

## Folder Structure

- `main.py` - Application entry point. Handles DB init and app launch.
- `config.py` - Contains constants, theme settings, API keys, and layout dimensions.
- `src/` - Core logic, UI components, file manager, database models, and assets.
- `data/` - (Ignored in Git) Local system database storage (`studyscan.db`) and attachment files.

## Contributing

Make sure to not commit local data files or the `.venv` directory. All changes should be made carefully preserving the standard styling set in `config.py`.

## License
MIT
