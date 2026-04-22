import json
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from app.slide_generator import SlideGenerator
from app.audio_generator import AudioGenerator
from app.video_generator import VideoGenerator
from app.validator import Validator
from app.utils import ensure_tick_audio
from app.utils import create_run_folder


class AgentState(Enum):
    IDLE = "idle"
    VALIDATING_INPUT = "validating_input"
    GENERATING_SLIDES = "generating_slides"
    GENERATING_AUDIO = "generating_audio"
    GENERATING_VIDEO = "generating_video"
    VALIDATING_OUTPUT = "validating_output"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class AgentConfig:
    theme: str = "classic"
    voice: str = "male_india"
    output_base_dir: str = "output"
    logo_path: str = "logo.png"
    mascot_path: str = "quiz_bull.png"
    tick_audio_path: str = "tick.mp3"


@dataclass
class AgentResult:
    success: bool
    state: AgentState
    message: str
    run_dir: str = ""
    slides_info: list = field(default_factory=list)
    audio_info: list = field(default_factory=list)
    video_info: dict = field(default_factory=dict)
    validation_results: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)


class QuizVideoAgent:
    def __init__(self, config: AgentConfig = None):
        self.config = config or AgentConfig()
        self.state = AgentState.IDLE
        self.progress_callback: Optional[Callable] = None

    def set_progress_callback(self, callback: Callable[[str, float], None]):
        self.progress_callback = callback

    def _update_progress(self, message: str, progress: float):
        if self.progress_callback:
            self.progress_callback(message, progress)

    def run(self, quiz_json: Dict) -> AgentResult:
        result = AgentResult(success=False, state=AgentState.IDLE, message="")

        try:
            self.state = AgentState.VALIDATING_INPUT
            self._update_progress("Validating input...", 5)

            is_valid, msg, quiz_data = Validator.validate_input_json(quiz_json)
            if not is_valid:
                result.state = AgentState.ERROR
                result.message = msg
                result.errors.append(msg)
                return result

            run_dir = create_run_folder(
                base_output=self.config.output_base_dir,
                quiz_title=quiz_json.get("title", "quiz")
            )
            slides_dir = run_dir / "slides"
            audio_dir = run_dir / "audio"
            video_dir = run_dir / "video"
            result.run_dir = str(run_dir)

            self.state = AgentState.GENERATING_SLIDES
            self._update_progress("Generating slides with logo and mascot...", 20)

            slide_gen = SlideGenerator(
                theme_name=self.config.theme,
                output_dir=str(slides_dir),
                logo_path=self.config.logo_path,
                mascot_path=self.config.mascot_path
            )
            slides_info = slide_gen.generate_all_slides(quiz_json)
            result.slides_info = slides_info

            self.state = AgentState.GENERATING_AUDIO
            self._update_progress("Generating voiceover...", 45)

            audio_gen = AudioGenerator(
                voice_id=self.config.voice,
                output_dir=str(audio_dir),
                rate="+10%",
                pitch="+3Hz"
            )
            tick_audio_path = ensure_tick_audio(self.config.tick_audio_path)
            audio_info = audio_gen.generate_audio_sync(slides_info)
            result.audio_info = audio_info

            self.state = AgentState.GENERATING_VIDEO
            self._update_progress("Generating video with timer bar and tick audio...", 70)
            video_gen = VideoGenerator(
                output_dir=str(video_dir),
                fps=24,
                tick_audio_path=tick_audio_path
            )

            safe_name = quiz_json.get("title", "quiz").replace(" ", "_")
            video_info = video_gen.generate_video(
                slides_info=slides_info,
                audio_info=audio_info,
                output_filename=f"{safe_name}.mp4"
            )
            result.video_info = video_info

            self.state = AgentState.VALIDATING_OUTPUT
            self._update_progress("Validating output...", 92)

            validation_results = Validator.full_validation(
                quiz_data=quiz_data,
                slides_info=slides_info,
                audio_info=audio_info,
                video_info=video_info
            )
            result.validation_results = validation_results

            if validation_results["overall"]:
                self.state = AgentState.COMPLETED
                result.success = True
                result.message = f"Video created successfully in {run_dir}"
                self._update_progress("Completed", 100)
            else:
                self.state = AgentState.ERROR
                result.message = "Output validation failed"
                result.errors.append("Validation failed")

            result.state = self.state
            return result

        except Exception as e:
            self.state = AgentState.ERROR
            result.state = self.state
            result.message = f"Pipeline error: {str(e)}"
            result.errors.append(str(e))
            return result

    def run_from_file(self, json_path: str) -> AgentResult:
        with open(json_path, "r", encoding="utf-8") as f:
            quiz_json = json.load(f)
        return self.run(quiz_json)
