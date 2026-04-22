import asyncio
from pathlib import Path
from typing import List, Dict, Any
import edge_tts
from pydub import AudioSegment


VOICES = {
    "male_india": "en-IN-PrabhatNeural",
    "female_india": "en-IN-NeerjaNeural",
    "male_us": "en-US-GuyNeural",
    "female_us": "en-US-JennyNeural",
    "male_uk": "en-GB-RyanNeural",
    "female_uk": "en-GB-SoniaNeural",
    "male_au": "en-AU-WilliamNeural",
    "female_au": "en-AU-NatashaNeural"    
}


class AudioGenerator:
    def __init__(
        self,
        voice_id: str = "male_india",
        output_dir: str = "output/audio",
        rate: str = "+8%",
        pitch: str = "+2Hz"
    ):
        self.voice = VOICES.get(voice_id, VOICES["male_india"])
        self.voice_id = voice_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.rate = rate
        self.pitch = pitch
        self.generated_audio = []

    async def _generate_single_audio(self, text: str, filename: str) -> Dict[str, Any]:
        filepath = self.output_dir / f"{filename}.mp3"

        communicate = edge_tts.Communicate(
            text=text,
            voice=self.voice,
            rate=self.rate,
            pitch=self.pitch
        )
        await communicate.save(str(filepath))

        audio = AudioSegment.from_file(str(filepath))
        duration = len(audio) / 1000.0

        return {
            "path": str(filepath),
            "duration": duration,
            "text": text
        }

    async def generate_all_audio(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.generated_audio = []

        for slide in slides_info:
            filename = f"{slide['index']:03d}_{slide['type']}"

            audio_info = await self._generate_single_audio(slide["text"], filename)

            row = {
                "slide_index": slide["index"],
                "slide_type": slide["type"],
                "audio_path": audio_info["path"],
                "audio_duration": audio_info["duration"],
                "text": slide["text"],
            }

            if slide["type"] == "question":
                row["pause_duration"] = slide.get("pause_duration", 10)

            self.generated_audio.append(row)

        return self.generated_audio

    def generate_audio_sync(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return asyncio.run(self.generate_all_audio(slides_info))