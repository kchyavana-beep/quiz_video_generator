from pathlib import Path
from datetime import datetime
from PIL import Image
from pydub import AudioSegment
from pydub.generators import Sine
import random


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)
    return path


def create_run_folder(base_output: str = "output", quiz_title: str = "quiz") -> Path:
    safe_title = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in quiz_title.strip().replace(" ", "_"))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(base_output) / f"{safe_title}_{timestamp}"
    ensure_dir(run_dir)
    ensure_dir(run_dir / "slides")
    ensure_dir(run_dir / "audio")
    ensure_dir(run_dir / "video")
    return run_dir


def load_rgba_image(path: str, max_size=None):
    img = Image.open(path).convert("RGBA")
    if max_size:
        img.thumbnail(max_size, Image.LANCZOS)
    return img


def paste_overlay(base_img: Image.Image, overlay_img: Image.Image, position: tuple):
    if base_img.mode != "RGBA":
        base_img = base_img.convert("RGBA")
    base_img.paste(overlay_img, position, overlay_img)
    return base_img


# CHANGED: Removed top-left (30, 200) and top-right (slide_w - mascot_w - 30, 200)
# positions. Mascot now only appears in the lower and middle zones:
#   - bottom-left, bottom-right  (safe, away from logo and question number badge)
#   - middle-left, middle-right  (vertically centered on slide)
# This prevents the mascot from blocking the logo in the top-right corner or
# overlapping the question-number badge in the top-left corner.
def get_random_mascot_position(slide_w: int, slide_h: int, mascot_w: int, mascot_h: int):
    mid_y = (slide_h - mascot_h) // 2          # vertical centre of slide

    positions = [
        (30, slide_h - mascot_h - 30),                       # bottom-left
        (slide_w - mascot_w - 30, slide_h - mascot_h - 30),  # bottom-right
        (30, mid_y),                                           # middle-left
        (slide_w - mascot_w - 30, mid_y),                     # middle-right
    ]
    return random.choice(positions)


def ensure_tick_audio(tick_path: str = "tick.mp3") -> str:
    tick_file = Path(tick_path)

    if tick_file.exists():
        return str(tick_file)

    # Create a simple synthetic tick sound
    tick = (
        Sine(1400)
        .to_audio_segment(duration=80)
        .fade_in(5)
        .fade_out(30)
        - 10
    )

    silence = AudioSegment.silent(duration=220)
    final_tick = tick + silence
    final_tick.export(str(tick_file), format="mp3")
    return str(tick_file)
