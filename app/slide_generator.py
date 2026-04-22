"""Slide generation module"""

from pathlib import Path
from typing import List, Dict, Any
from PIL import Image
import sys
sys.path.append(str(Path(__file__).parent.parent))

from templates.theme_classic import ClassicTheme
from templates.theme_modern import ModernTheme
from templates.theme_neon import NeonTheme


THEMES = {
    "classic": ClassicTheme,
    "modern": ModernTheme,
    "neon": NeonTheme
}


class SlideGenerator:
    def __init__(self, theme_name: str = "classic", output_dir: str = "output/slides"):
        self.theme = THEMES.get(theme_name.lower(), ClassicTheme)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_slides: List[Dict[str, Any]] = []
    
    def generate_all_slides(self, quiz_data: Dict) -> List[Dict[str, Any]]:
        """Generate all slides for the quiz"""
        self.generated_slides = []
        slide_index = 0
        
        # 1. Introduction slide
        intro_slide = self.theme.create_intro_slide(
            quiz_data.get("title", "Quiz Time!"),
            quiz_data.get("introduction", "Welcome to the quiz!")
        )
        slide_path = self._save_slide(intro_slide, slide_index, "intro")
        self.generated_slides.append({
            "index": slide_index,
            "type": "intro",
            "path": str(slide_path),
            "text": f"{quiz_data.get('title', 'Quiz Time!')}. {quiz_data.get('introduction', '')}",
            "duration": None  # Will be set based on audio
        })
        slide_index += 1
        
        # 2. Question and Answer slides
        for q in quiz_data.get("questions", []):
            # Question slide
            q_slide = self.theme.create_question_slide(
                q["id"],
                q["question"]
            )
            q_path = self._save_slide(q_slide, slide_index, f"question_{q['id']}")
            self.generated_slides.append({
                "index": slide_index,
                "type": "question",
                "question_id": q["id"],
                "path": str(q_path),
                "text": f"Question {q['id']}. {q['question']}",
                "pause_duration": q.get("pause_duration", 10),
                "duration": None
            })
            slide_index += 1
            
            # Answer slide
            a_slide = self.theme.create_answer_slide(
                q["id"],
                q["question"],
                q["answer"]
            )
            a_path = self._save_slide(a_slide, slide_index, f"answer_{q['id']}")
            self.generated_slides.append({
                "index": slide_index,
                "type": "answer",
                "question_id": q["id"],
                "path": str(a_path),
                "text": f"The answer is: {q['answer']}",
                "duration": None
            })
            slide_index += 1
        
        # 3. Subscribe slide
        if quiz_data.get("subscribe_message"):
            sub_slide = self.theme.create_subscribe_slide(quiz_data["subscribe_message"])
            sub_path = self._save_slide(sub_slide, slide_index, "subscribe")
            self.generated_slides.append({
                "index": slide_index,
                "type": "subscribe",
                "path": str(sub_path),
                "text": quiz_data["subscribe_message"],
                "duration": None
            })
            slide_index += 1
        
        # 4. Thank you/outro slide
        if quiz_data.get("thank_you_message"):
            outro_slide = self.theme.create_outro_slide(quiz_data["thank_you_message"])
            outro_path = self._save_slide(outro_slide, slide_index, "outro")
            self.generated_slides.append({
                "index": slide_index,
                "type": "outro",
                "path": str(outro_path),
                "text": quiz_data["thank_you_message"],
                "duration": None
            })
        
        return self.generated_slides
    
    def _save_slide(self, image: Image.Image, index: int, name: str) -> Path:
        """Save slide image to disk"""
        filename = f"{index:03d}_{name}.png"
        filepath = self.output_dir / filename
        image.save(filepath, "PNG", quality=95)
        return filepath
    
    def get_slides_info(self) -> List[Dict[str, Any]]:
        """Return info about generated slides"""
        return self.generated_slides
