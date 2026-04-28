import json
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from app.slide_generator import SlideGenerator
from app.audio_generator import AudioGenerator
from app.video_generator import VideoGenerator
from app.validator import Validator
from app.utils import ensure_tick_audio, create_run_folder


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
    questions_per_part: int = 5  # for segmented merge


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
        self.progress_callback: Optional[Callable[[str, float], None]] = None

    # ---------------- progress helper ----------------
    def set_progress_callback(self, cb: Callable[[str, float], None]):
        self.progress_callback = cb

    def _progress(self, msg: str, pct: float):
        if self.progress_callback:
            self.progress_callback(msg, pct)

    # ---------------- main pipeline ----------------
    def run(self, quiz_json: Dict) -> AgentResult:
        result = AgentResult(success=False, state=AgentState.IDLE, message="")
        try:
            # Validate JSON
            self.state = AgentState.VALIDATING_INPUT
            self._progress("Validating input...", 5)
            ok, msg, quiz_data = Validator.validate_input_json(quiz_json)
            if not ok:
                raise ValueError(msg)

            run_dir = create_run_folder(self.config.output_base_dir, quiz_json.get("title", "quiz"))
            slides_dir, audio_dir, video_dir = run_dir / "slides", run_dir / "audio", run_dir / "video"
            result.run_dir = str(run_dir)

            # Slides
            self.state = AgentState.GENERATING_SLIDES
            self._progress("Generating slides...", 20)
            sgen = SlideGenerator(
                theme_name=self.config.theme,
                output_dir=str(slides_dir),
                logo_path=self.config.logo_path,
                mascot_path=self.config.mascot_path
            )
            slides = sgen.generate_all_slides(quiz_json)
            result.slides_info = slides

            # Audio parallel
            self.state = AgentState.GENERATING_AUDIO
            self._progress("Generating voiceovers...", 45)
            ag = AudioGenerator(
                voice_id=self.config.voice,
                output_dir=str(audio_dir),
                rate="+10%",
                pitch="+3Hz",
                max_parallel=6
            )
            audio = ag.generate_audio_sync(slides)
            result.audio_info = audio
            tick_audio_path = ensure_tick_audio(self.config.tick_audio_path)

            # Segmented video
            self.state = AgentState.GENERATING_VIDEO
            self._progress("Generating segmented videos...", 70)
            vgen = VideoGenerator(str(video_dir), tick_audio_path=tick_audio_path)
            safe_title = quiz_json.get("title", "quiz").replace(" ", "_")
            vinfo = vgen.generate_video_segmented(slides, audio, f"{safe_title}_final.mp4", self.config.questions_per_part)
            result.video_info = vinfo

            # Validate
            self.state = AgentState.VALIDATING_OUTPUT
            self._progress("Validating output...", 95)
            validation = Validator.full_validation(quiz_data, slides, audio, vinfo)
            result.validation_results = validation

            if validation["overall"]:
                self.state = AgentState.COMPLETED
                result.success = True
                result.message = f"✅ Video ready: {vinfo['output_path']}"
                self._progress("Complete", 100)
            else:
                raise RuntimeError("Validation failed")

        except Exception as e:
            self.state = AgentState.ERROR
            result.message = f"Pipeline error: {e}"
            result.errors.append(str(e))
        result.state = self.state
        return result

    def run_from_file(self, json_path: str) -> AgentResult:
        quiz_json = json.loads(Path(json_path).read_text(encoding="utf-8"))
        return self.run(quiz_json)
