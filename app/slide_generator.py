from pathlib import Path
from typing import List, Dict, Any
from PIL import Image
import sys

sys.path.append(str(Path(__file__).parent.parent))

from templates.theme_classic import ClassicTheme
from templates.theme_modern import ModernTheme
from templates.theme_neon import NeonTheme
from app.utils import load_rgba_image, paste_overlay, get_random_mascot_position


THEMES = {
    "classic": ClassicTheme,
    "modern": ModernTheme,
    "neon": NeonTheme
}


class SlideGenerator:
    def __init__(
        self,
        theme_name: str = "classic",
        output_dir: str = "output/slides",
        logo_path: str = "logo.png",
        mascot_path: str = "quiz_bull.png"
    ):
        self.theme = THEMES.get(theme_name.lower(), ClassicTheme)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_slides: List[Dict[str, Any]] = []
        self.logo_path = Path(logo_path)
        self.mascot_path = Path(mascot_path)

    def _apply_branding(self, slide: Image.Image, slide_type: str) -> Image.Image:
        slide = slide.convert("RGBA")
        slide_w, slide_h = slide.size

        # Add logo on every slide
        if self.logo_path.exists():
            logo = load_rgba_image(str(self.logo_path), max_size=(180, 180))
            lx = slide_w - logo.width - 30
            ly = 30
            slide = paste_overlay(slide, logo, (lx, ly))

        # Add mascot on selected slides
        if self.mascot_path.exists() and slide_type in {"intro", "question", "subscribe", "outro"}:
            mascot = load_rgba_image(str(self.mascot_path), max_size=(260, 260))
            mx, my = get_random_mascot_position(slide_w, slide_h, mascot.width, mascot.height)
            slide = paste_overlay(slide, mascot, (mx, my))

        return slide.convert("RGB")

    def generate_all_slides(self, quiz_data: Dict) -> List[Dict[str, Any]]:
        self.generated_slides = []
        slide_index = 0

        intro_slide = self.theme.create_intro_slide(
            quiz_data.get("title", "Quiz Time!"),
            quiz_data.get("introduction", "Welcome to the quiz!")
        )
        intro_slide = self._apply_branding(intro_slide, "intro")
        slide_path = self._save_slide(intro_slide, slide_index, "intro")
        self.generated_slides.append({
            "index": slide_index,
            "type": "intro",
            "path": str(slide_path),
            "text": f"{quiz_data.get('title', 'Quiz Time!')}. {quiz_data.get('introduction', '')}",
            "duration": None
        })
        slide_index += 1

        for q in quiz_data.get("questions", []):
            q_slide = self.theme.create_question_slide(q["id"], q["question"])
            q_slide = self._apply_branding(q_slide, "question")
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

            a_slide = self.theme.create_answer_slide(q["id"], q["question"], q["answer"])
            a_slide = self._apply_branding(a_slide, "answer")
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

        if quiz_data.get("subscribe_message"):
            sub_slide = self.theme.create_subscribe_slide(quiz_data["subscribe_message"])
            sub_slide = self._apply_branding(sub_slide, "subscribe")
            sub_path = self._save_slide(sub_slide, slide_index, "subscribe")
            self.generated_slides.append({
                "index": slide_index,
                "type": "subscribe",
                "path": str(sub_path),
                "text": quiz_data["subscribe_message"],
                "duration": None
            })
            slide_index += 1

        if quiz_data.get("thank_you_message"):
            outro_slide = self.theme.create_outro_slide(quiz_data["thank_you_message"])
            outro_slide = self._apply_branding(outro_slide, "outro")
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
        filename = f"{index:03d}_{name}.png"
        filepath = self.output_dir / filename
        image.save(filepath, "PNG", quality=95)
        return filepath
