"""Audio generation module using edge-tts for high-quality voices"""

import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional
import edge_tts
from pydub import AudioSegment
import io


# Available voices - native English speakers
VOICES = {
    "male_us": "en-US-GuyNeural",
    "female_us": "en-US-JennyNeural", 
    "male_uk": "en-GB-RyanNeural",
    "female_uk": "en-GB-SoniaNeural",
    "male_au": "en-AU-WilliamNeural",
    "female_au": "en-AU-NatashaNeural"
}


class AudioGenerator:
    def __init__(self, voice_id: str = "male_us", output_dir: str = "output/audio"):
        self.voice = VOICES.get(voice_id, VOICES["male_us"])
        self.voice_id = voice_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_audio: List[Dict[str, Any]] = []
    
    async def _generate_single_audio(self, text: str, filename: str) -> Dict[str, Any]:
        """Generate audio for a single text using edge-tts"""
        filepath = self.output_dir / f"{filename}.mp3"
        
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(str(filepath))
        
        # Get duration
        audio = AudioSegment.from_mp3(str(filepath))
        duration = len(audio) / 1000.0  # Convert to seconds
        
        return {
            "path": str(filepath),
            "duration": duration,
            "text": text
        }
    
    async def generate_all_audio(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate audio for all slides"""
        self.generated_audio = []
        
        for slide in slides_info:
            filename = f"{slide['index']:03d}_{slide['type']}"
            
            try:
                audio_info = await self._generate_single_audio(
                    slide["text"],
                    filename
                )
                
                # Update slide with audio info
                slide_audio = {
                    "slide_index": slide["index"],
                    "slide_type": slide["type"],
                    "audio_path": audio_info["path"],
                    "audio_duration": audio_info["duration"],
                    "text": audio_info["text"]
                }
                
                # Add pause duration for question slides
                if slide["type"] == "question":
                    slide_audio["pause_duration"] = slide.get("pause_duration", 10)
                
                self.generated_audio.append(slide_audio)
                
            except Exception as e:
                print(f"Error generating audio for slide {slide['index']}: {e}")
                # Fallback: create silent audio
                slide_audio = {
                    "slide_index": slide["index"],
                    "slide_type": slide["type"],
                    "audio_path": None,
                    "audio_duration": 5.0,  # Default 5 seconds
                    "text": slide["text"],
                    "error": str(e)
                }
                self.generated_audio.append(slide_audio)
        
        return self.generated_audio
    
    def generate_audio_sync(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Synchronous wrapper for audio generation"""
        return asyncio.run(self.generate_all_audio(slides_info))
    
    def get_audio_info(self) -> List[Dict[str, Any]]:
        """Return info about generated audio"""
        return self.generated_audio


# Fallback using gTTS if edge-tts fails
class GTTSAudioGenerator:
    """Fallback audio generator using gTTS"""
    
    def __init__(self, output_dir: str = "output/audio"):
        from gtts import gTTS
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_audio = []
    
    def generate_all_audio(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        from gtts import gTTS
        from pydub import AudioSegment
        
        self.generated_audio = []
        
        for slide in slides_info:
            filename = f"{slide['index']:03d}_{slide['type']}.mp3"
            filepath = self.output_dir / filename
            
            try:
                tts = gTTS(text=slide["text"], lang='en', slow=False)
                tts.save(str(filepath))
                
                audio = AudioSegment.from_mp3(str(filepath))
                duration = len(audio) / 1000.0
                
                slide_audio = {
                    "slide_index": slide["index"],
                    "slide_type": slide["type"],
                    "audio_path": str(filepath),
                    "audio_duration": duration,
                    "text": slide["text"]
                }
                
                if slide["type"] == "question":
                    slide_audio["pause_duration"] = slide.get("pause_duration", 10)
                
                self.generated_audio.append(slide_audio)
                
            except Exception as e:
                print(f"gTTS error: {e}")
                self.generated_audio.append({
                    "slide_index": slide["index"],
                    "slide_type": slide["type"],
                    "audio_path": None,
                    "audio_duration": 5.0,
                    "text": slide["text"],
                    "error": str(e)
                })
        
        return self.generated_audio