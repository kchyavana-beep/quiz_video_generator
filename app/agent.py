"""Main orchestration agent for quiz video generation"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from app.slide_generator import SlideGenerator
from app.audio_generator import AudioGenerator, GTTSAudioGenerator
from app.video_generator import VideoGenerator
from app.validator import Validator, QuizData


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
    voice: str = "male_us"
    output_base_dir: str = "output"
    use_edge_tts: bool = True  # Use high-quality edge-tts vs gTTS fallback


@dataclass
class AgentResult:
    success: bool
    state: AgentState
    message: str
    slides_info: list = field(default_factory=list)
    audio_info: list = field(default_factory=list)
    video_info: dict = field(default_factory=dict)
    validation_results: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)


class QuizVideoAgent:
    """
    Main agent that orchestrates the entire quiz video generation pipeline.
    
    Steps:
    1. Validate input JSON
    2. Generate slides based on theme
    3. Generate audio voiceover
    4. Combine into video with pauses
    5. Validate output
    """
    
    def __init__(self, config: AgentConfig = None):
        self.config = config or AgentConfig()
        self.state = AgentState.IDLE
        self.progress_callback: Optional[Callable] = None
        
        # Initialize output directories
        self.output_base = Path(self.config.output_base_dir)
        self.slides_dir = self.output_base / "slides"
        self.audio_dir = self.output_base / "audio"
        self.video_dir = self.output_base / "videos"
        
        for d in [self.slides_dir, self.audio_dir, self.video_dir]:
            d.mkdir(parents=True, exist_ok=True)
    
    def set_progress_callback(self, callback: Callable[[str, float], None]):
        """Set callback for progress updates: callback(message, progress_percentage)"""
        self.progress_callback = callback
    
    def _update_progress(self, message: str, progress: float):
        """Update progress if callback is set"""
        if self.progress_callback:
            self.progress_callback(message, progress)
    
    def run(self, quiz_json: Dict) -> AgentResult:
        """
        Main execution method - runs the full pipeline.
        
        Args:
            quiz_json: Dictionary containing quiz data
            
        Returns:
            AgentResult with all generation info
        """
        result = AgentResult(
            success=False,
            state=AgentState.IDLE,
            message=""
        )
        
        try:
            # Step 1: Validate input
            self.state = AgentState.VALIDATING_INPUT
            self._update_progress("Validating input...", 5)
            
            is_valid, msg, quiz_data = Validator.validate_input_json(quiz_json)
            if not is_valid:
                result.state = AgentState.ERROR
                result.message = f"Input validation failed: {msg}"
                result.errors.append(msg)
                return result
            
            self._update_progress(f"Input valid: {len(quiz_data.questions)} questions", 10)
            
            # Step 2: Generate slides
            self.state = AgentState.GENERATING_SLIDES
            self._update_progress("Generating slides...", 15)
            
            slide_gen = SlideGenerator(
                theme_name=self.config.theme,
                output_dir=str(self.slides_dir)
            )
            slides_info = slide_gen.generate_all_slides(quiz_json)
            result.slides_info = slides_info
            
            self._update_progress(f"Generated {len(slides_info)} slides", 35)
            
            # Step 3: Generate audio
            self.state = AgentState.GENERATING_AUDIO
            self._update_progress("Generating voiceover...", 40)
            
            try:
                if self.config.use_edge_tts:
                    audio_gen = AudioGenerator(
                        voice_id=self.config.voice,
                        output_dir=str(self.audio_dir)
                    )
                    audio_info = audio_gen.generate_audio_sync(slides_info)
                else:
                    raise Exception("Using gTTS fallback")
            except Exception as e:
                # Fallback to gTTS
                self._update_progress("Using fallback TTS...", 45)
                audio_gen = GTTSAudioGenerator(output_dir=str(self.audio_dir))
                audio_info = audio_gen.generate_all_audio(slides_info)
            
            result.audio_info = audio_info
            self._update_progress(f"Generated {len(audio_info)} audio files", 65)
            
            # Step 4: Generate video
            self.state = AgentState.GENERATING_VIDEO
            self._update_progress("Assembling video...", 70)
            
            video_gen = VideoGenerator(output_dir=str(self.video_dir))
            video_info = video_gen.generate_video(
                slides_info=slides_info,
                audio_info=audio_info,
                output_filename=f"{quiz_data.title.replace(' ', '_')}_quiz.mp4"
            )
            result.video_info = video_info
            
            self._update_progress("Video assembled", 90)
            
            # Step 5: Validate output
            self.state = AgentState.VALIDATING_OUTPUT
            self._update_progress("Validating output...", 95)
            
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
                result.message = f"Video generated successfully: {video_info['output_path']}"
                self._update_progress("Complete!", 100)
            else:
                self.state = AgentState.ERROR
                failed_steps = [k for k, v in validation_results.items() 
                               if isinstance(v, dict) and not v.get("valid", True)]
                result.message = f"Validation failed for: {failed_steps}"
                result.errors.append(result.message)
            
            result.state = self.state
            return result
            
        except Exception as e:
            self.state = AgentState.ERROR
            result.state = self.state
            result.message = f"Pipeline error: {str(e)}"
            result.errors.append(str(e))
            return result
    
    def run_from_file(self, json_path: str) -> AgentResult:
        """Load JSON from file and run pipeline"""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                quiz_json = json.load(f)
            return self.run(quiz_json)
        except FileNotFoundError:
            return AgentResult(
                success=False,
                state=AgentState.ERROR,
                message=f"File not found: {json_path}",
                errors=[f"File not found: {json_path}"]
            )
        except json.JSONDecodeError as e:
            return AgentResult(
                success=False,
                state=AgentState.ERROR,
                message=f"Invalid JSON: {str(e)}",
                errors=[f"Invalid JSON: {str(e)}"]
            )
