"""
AI service — talks to Groq API for summaries, quizzes, flashcards, etc.
"""

import requests
import json
from typing import Optional, Dict, Any, List
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import GROK_API_KEY


class AIService:
    """Handles all AI calls to Groq's LLaMA model."""
    
    # Groq API endpoint
    BASE_URL = "https://api.groq.com/openai/v1/chat/completions"
    
    # Model to use
    MODEL = "llama-3.3-70b-versatile"
    
    def __init__(self):
        self.api_key = GROK_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def _make_request(self, messages: List[Dict], max_tokens: int = 1000) -> Optional[str]:
        """Send a chat completion request. Returns the response text or None."""
        try:
            payload = {
                "model": self.MODEL,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            response = requests.post(
                self.BASE_URL,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return data['choices'][0]['message']['content']
            else:
                from src.utils.error_handler import log_error
                log_error(Exception(f"API Error: {response.status_code}"), "AI API request failed")
                return None
                
        except requests.exceptions.Timeout:
            from src.utils.error_handler import log_error
            log_error(Exception("API timeout"), "AI request timed out")
            return None
        except Exception as e:
            from src.utils.error_handler import log_error
            log_error(e, "AI request failed")
            return None
    
    def _clean_markdown(self, text: str) -> str:
        """Strip markdown formatting from AI responses so they display as plain text."""
        import re
        
        if not text:
            return text
        
        # Strip bold markers
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        
        # Strip italic markers
        text = re.sub(r'\*([^*]+)\*', r'\1', text)
        
        # Turn markdown bullets into proper bullet chars
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            # Top-level bullets
            if stripped.startswith('- ') or stripped.startswith('* '):
                cleaned_lines.append('• ' + stripped[2:])
            # Sub-bullets (indented)
            elif line.startswith('  - ') or line.startswith('  * '):
                cleaned_lines.append('  ◦ ' + stripped[2:])
            elif line.startswith('    - ') or line.startswith('    * '):
                cleaned_lines.append('    ▪ ' + stripped[2:])
            else:
                cleaned_lines.append(line)
        
        text = '\n'.join(cleaned_lines)
        
        # Strip heading markers (### Title -> Title)
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        
        # Strip inline code backticks
        text = re.sub(r'`([^`]+)`', r'\1', text)
        
        return text.strip()
    
    def generate_summary(self, text: str, style: str = "bullet") -> Optional[str]:
        """Summarize text. Style can be 'bullet', 'paragraph', or 'key_points'."""
        if not text or len(text.strip()) < 50:
            return "Text is too short to summarize."
        
        style_instructions = {
            "bullet": "Format as bullet points using • symbol. Do NOT use markdown (* or **). Use plain text only.",
            "paragraph": "Format as a concise paragraph. Do NOT use markdown. Use plain text only.",
            "key_points": "Extract only the most important key points as a numbered list (1. 2. 3.). Do NOT use markdown. Use plain text only."
        }
        
        prompt = f"""Summarize the following text for a student studying for exams.
{style_instructions.get(style, style_instructions['bullet'])}

IMPORTANT FORMATTING RULES:
- Use • for bullet points, NOT * or -
- Do NOT use **bold** or *italic* markdown syntax
- Use plain text only
- Keep each bullet point on its own line
- Keep it concise but include all important information

Focus on: key concepts, definitions, important facts, and conclusions.

Text to summarize:
{text[:8000]}  

Summary:"""
        
        messages = [
            {"role": "system", "content": "You are a helpful study assistant. Always format responses in plain text without markdown. Use • for bullet points, never use * or **."},
            {"role": "user", "content": prompt}
        ]
        
        result = self._make_request(messages, max_tokens=1500)
        return self._clean_markdown(result) if result else None
    
    def summarize_selection(self, text: str) -> Optional[str]:
        """Quick 2-3 sentence summary of a text selection."""
        if not text or len(text.strip()) < 20:
            return "Selection is too short to summarize."
        
        prompt = f"""Briefly explain this text in 2-3 sentences:

{text[:2000]}

Brief explanation:"""
        
        messages = [
            {"role": "system", "content": "You are a helpful study assistant. Give brief, clear explanations."},
            {"role": "user", "content": prompt}
        ]
        
        result = self._make_request(messages, max_tokens=300)
        return self._clean_markdown(result) if result else None
    
    def extract_key_points(self, text: str, max_points: int = 10) -> Optional[str]:
        """Pull out the most important points as a numbered list."""
        if not text or len(text.strip()) < 50:
            return "Text is too short to extract key points."
        
        prompt = f"""Extract the {max_points} most important key points from this text.
Format as a numbered list (1. 2. 3.).
Each point should be a complete, self-contained fact or concept.
Do NOT use markdown formatting (* or **). Use plain text only.

Text:
{text[:8000]}

Key Points:"""
        
        messages = [
            {"role": "system", "content": "You are a study assistant that extracts key learning points from educational content."},
            {"role": "user", "content": prompt}
        ]
        
        result = self._make_request(messages, max_tokens=1000)
        return self._clean_markdown(result) if result else None
    
    def generate_definitions(self, text: str) -> Optional[str]:
        """Find key terms in text and define them."""
        prompt = f"""Identify important terms/concepts in this text and provide clear definitions.
Format as:
**Term**: Definition

Text:
{text[:6000]}

Terms and Definitions:"""
        
        messages = [
            {"role": "system", "content": "You are a study assistant that helps students understand key terminology."},
            {"role": "user", "content": prompt}
        ]
        
        return self._make_request(messages, max_tokens=1000)
    
    def answer_question(self, context: str, question: str) -> Optional[str]:
        """Answer a student question using only the note content as context."""
        if not context or len(context.strip()) < 20:
            return "There's not enough content to answer questions."
        
        if not question or len(question.strip()) < 3:
            return "Please ask a complete question."
        
        prompt = f"""Based on the following study notes, answer the student's question.
Use ONLY the information from the notes. If the answer isn't in the notes, say so.
Explain in simple, clear terms that a student can understand.

Study Notes:
{context[:8000]}

Question: {question}

Answer:"""
        
        messages = [
            {"role": "system", "content": "You are a helpful study tutor. Answer questions based only on the provided notes. Give clear, educational explanations."},
            {"role": "user", "content": prompt}
        ]
        
        return self._make_request(messages, max_tokens=1000)
    
    def generate_quiz_mcq(self, text: str, num_questions: int = 5) -> Optional[List[Dict]]:
        """Generate MCQ quiz from text. Returns parsed JSON list or None."""
        if not text or len(text.strip()) < 100:
            return None
        
        prompt = f"""Create {num_questions} multiple-choice quiz questions from this study material.
For each question, provide exactly 4 options (A, B, C, D) with one correct answer.

Return ONLY a valid JSON array with this exact format (no extra text):
[
  {{
    "question": "What is...?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct": 0,
    "explanation": "Brief explanation of why this is correct"
  }}
]

The "correct" field is the index (0-3) of the correct option.

Study Material:
{text[:6000]}

JSON Quiz:"""
        
        messages = [
            {"role": "system", "content": "You are a quiz generator. Return ONLY valid JSON, no markdown or extra text."},
            {"role": "user", "content": prompt}
        ]
        
        result = self._make_request(messages, max_tokens=2000)
        
        if result:
            try:
                # Strip markdown code fences if the model wrapped the JSON
                cleaned = result.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                cleaned = cleaned.strip()
                
                import json
                return json.loads(cleaned)
            except:
                return None
        return None
    
    def generate_quiz_short(self, text: str, num_questions: int = 5) -> Optional[List[Dict]]:
        """Generate short-answer quiz from text. Returns parsed JSON list or None."""
        if not text or len(text.strip()) < 100:
            return None
        
        prompt = f"""Create {num_questions} short-answer quiz questions from this study material.
Questions should test understanding and recall of key concepts.

Return ONLY a valid JSON array with this exact format (no extra text):
[
  {{
    "question": "Explain what is...?",
    "answer": "The correct answer",
    "keywords": ["key1", "key2", "key3"]
  }}
]

The "keywords" are important words that should appear in a correct answer.

Study Material:
{text[:6000]}

JSON Quiz:"""
        
        messages = [
            {"role": "system", "content": "You are a quiz generator. Return ONLY valid JSON, no markdown or extra text."},
            {"role": "user", "content": prompt}
        ]
        
        result = self._make_request(messages, max_tokens=2000)
        
        if result:
            try:
                cleaned = result.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                cleaned = cleaned.strip()
                
                import json
                return json.loads(cleaned)
            except:
                return None
        return None
    
    def generate_flashcards(self, text: str, num_cards: int = 10) -> Optional[List[Dict]]:
        """Create front/back flashcards from text. Returns parsed JSON list or None."""
        if not text or len(text.strip()) < 100:
            return None
        
        prompt = f"""Create {num_cards} flashcards from this study material.
Each flashcard should have a question on the front and answer on the back.
Focus on key concepts, definitions, and important facts.

Return ONLY a valid JSON array with this exact format (no extra text):
[
  {{
    "front": "Question or term",
    "back": "Answer or definition"
  }}
]

Study Material:
{text[:6000]}

JSON Flashcards:"""
        
        messages = [
            {"role": "system", "content": "You are a flashcard generator. Return ONLY valid JSON, no markdown or extra text."},
            {"role": "user", "content": prompt}
        ]
        
        result = self._make_request(messages, max_tokens=2000)
        
        if result:
            try:
                cleaned = result.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                cleaned = cleaned.strip()
                
                import json
                return json.loads(cleaned)
            except:
                return None
        return None
    
    @staticmethod
    def generate_practice_questions(content: str, num_questions: int = 5) -> List[Dict[str, Any]]:
        """Generate mixed practice questions. Falls back to a default if AI fails."""
        service = get_ai_service()
        
        prompt = f"""Based on this content, generate {num_questions} practice questions.
Return a JSON array with each question having:
- "question": the question text
- "type": "mcq" or "short_answer"
- "options": array of 4 options (for mcq only)
- "answer": the correct answer
- "topic": brief topic/concept name

Content:
{content[:4000]}

Return ONLY valid JSON array, no other text."""
        
        messages = [
            {"role": "system", "content": "You are a study question generator. Return only valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = service._make_request(messages, max_tokens=2000)
            if response:
                # Strip code fences from the response
                response = response.strip()
                if response.startswith('```'):
                    response = response.split('```')[1]
                    if response.startswith('json'):
                        response = response[4:]
                
                questions = json.loads(response)
                if isinstance(questions, list):
                    return questions[:num_questions]
        except Exception as e:
            print(f"Error generating practice questions: {e}")
        
        # Fallback if AI doesn't cooperate
        return [
            {
                "question": "What is the main topic of this content?",
                "type": "short_answer",
                "answer": "Main concepts",
                "topic": "Overview"
            }
        ]


# Reuse a single instance
_ai_service = None

def get_ai_service() -> AIService:
    """Get or create the shared AI service instance."""
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service
