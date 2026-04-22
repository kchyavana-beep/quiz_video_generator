"""Validation module for input/output verification"""

from pathlib import Path
from typing import Dict, Any, List, Tuple
import json
from pydantic import BaseModel, Field, validator
from typing import Optional


class Question(BaseModel):
    id: int
    question: str
    answer: str
    pause_duration: Optional[int] = Field(default=10, ge=5, le=30)
    
    @validator('question')
    def question_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Question cannot be empty')
        return v.strip()
    
    @validator('answer')
    def answer_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Answer cannot be empty')
        return v.strip()


class QuizData(BaseModel):
    title: str = Field(default="Quiz Time!")
    introduction: Optional[str] = Field(default="Welcome to the quiz!")
    subscribe_message: Optional[str] = None
    thank_you_message: Optional[str] = Field(default="Thank you for watching!")
    questions: List[Question]
    
    @validator('questions')
    def at_least_one_question(cls, v):
        if not v:
            raise ValueError('Must have at least one question')
        return v


class Validator:
    """Validates input JSON and output artifacts"""
    
    @staticmethod
    def validate_input_json(json_data: Dict) -> Tuple[bool, str, Optional[QuizData]]:
        """
        Validate input JSON structure and content.
        Returns: (is_valid, message, parsed_data)
        """
        try:
            quiz_data = QuizData(**json_data)
            return True, f"Valid quiz with {len(quiz_data.questions)} questions", quiz_data
        except Exception as e:
            return False, f"Validation error: {str(e)}", None
    
    @staticmethod
    def validate_slides(slides_info: List[Dict], quiz_data: QuizData) -> Tuple[bool, str]:
        """Verify all expected slides were generated"""
        expected_count = (
            1 +  # intro
            len(quiz_data.questions) * 2 +  # question + answer per Q
            (1 if quiz_data.subscribe_message else 0) +  # subscribe
            (1 if quiz_data.thank_you_message else 0)   # outro
        )
        
        actual_count = len(slides_info)
        
        if actual_count != expected_count:
            return False, f"Expected {expected_count} slides, got {actual_count}"
        
        # Check all slide files exist
        missing_files = []
        for slide in slides_info:
            if not Path(slide["path"]).exists():
                missing_files.append(slide["path"])
        
        if missing_files:
            return False, f"Missing slide files: {missing_files}"
        
        return True, f"All {actual_count} slides validated successfully"
    
    @staticmethod
    def validate_audio(audio_info: List[Dict], slides_info: List[Dict]) -> Tuple[bool, str]:
        """Verify audio was generated for all slides"""
        slide_indices = {s["index"] for s in slides_info}
        audio_indices = {a["slide_index"] for a in audio_info}
        
        missing_audio = slide_indices - audio_indices
        if missing_audio:
            return False, f"Missing audio for slides: {missing_audio}"
        
        # Check audio files exist
        missing_files = []
        for audio in audio_info:
            if audio.get("audio_path") and not Path(audio["audio_path"]).exists():
                missing_files.append(audio["audio_path"])
        
        if missing_files:
            return False, f"Missing audio files: {missing_files}"
        
        return True, f"All {len(audio_info)} audio files validated successfully"
    
    @staticmethod
    def validate_video(video_info: Dict) -> Tuple[bool, str]:
        """Verify final video was created"""
        video_path = Path(video_info.get("output_path", ""))
        
        if not video_path.exists():
            return False, f"Video file not found: {video_path}"
        
        file_size = video_path.stat().st_size
        if file_size < 1000:  # Less than 1KB is probably an error
            return False, f"Video file too small ({file_size} bytes), likely corrupted"
        
        return True, f"Video validated: {video_path.name} ({file_size / 1024 / 1024:.1f} MB)"
    
    @staticmethod
    def full_validation(
        quiz_data: QuizData,
        slides_info: List[Dict],
        audio_info: List[Dict],
        video_info: Dict
    ) -> Dict[str, Any]:
        """Run full validation pipeline"""
        results = {
            "input": {"valid": True, "message": "Input pre-validated"},
            "slides": {},
            "audio": {},
            "video": {},
            "overall": True
        }
        
        # Validate slides
        valid, msg = Validator.validate_slides(slides_info, quiz_data)
        results["slides"] = {"valid": valid, "message": msg}
        results["overall"] = results["overall"] and valid
        
        # Validate audio
        valid, msg = Validator.validate_audio(audio_info, slides_info)
        results["audio"] = {"valid": valid, "message": msg}
        results["overall"] = results["overall"] and valid
        
        # Validate video
        valid, msg = Validator.validate_video(video_info)
        results["video"] = {"valid": valid, "message": msg}
        results["overall"] = results["overall"] and valid
        
        return results
