import asyncio
from pathlib import Path
from typing import List, Dict, Any
import edge_tts
from pydub import AudioSegment

# Optional: fallback local engine (for offline mode)
import pyttsx3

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
        pitch: str = "+2Hz",
        use_local_fallback: bool = False,
        max_parallel: int = 5
    ):
        self.voice = VOICES.get(voice_id, VOICES["male_india"])
        self.voice_id = voice_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.rate = rate
        self.pitch = pitch
        self.generated_audio: List[Dict[str, Any]] = []
        self.max_parallel = max_parallel
        self.use_local_fallback = use_local_fallback

    def _file_duration(self, path: Path) -> float:
        return len(AudioSegment.from_file(str(path))) / 1000.0

    async def _generate_single_audio(self, text: str, filename: str) -> Dict[str, Any]:
        filepath = self.output_dir / f"{filename}.mp3"

        # --- caching ---
        if filepath.exists():
            dur = self._file_duration(filepath)
            return {"path": str(filepath), "duration": dur, "text": text}

        if self.use_local_fallback:
            # uses pyttsx3 (local engine)
            engine = pyttsx3.init()
            engine.save_to_file(text, str(filepath))
            engine.runAndWait()
        else:
            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate, pitch=self.pitch)
            await communicate.save(str(filepath))

        duration = self._file_duration(filepath)
        return {"path": str(filepath), "duration": duration, "text": text}

    async def generate_all_audio(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.generated_audio = []

        async def process_slide(slide):
            filename = f"{slide['index']:03d}_{slide['type']}"
            text = slide["text"][:4800]  # avoid 5000‑char edge‑tts limit
            info = await self._generate_single_audio(text, filename)
            row = {
                "slide_index": slide["index"],
                "slide_type": slide["type"],
                "audio_path": info["path"],
                "audio_duration": info["duration"],
                "text": text
            }
            if slide["type"] == "question":
                row["pause_duration"] = slide.get("pause_duration", 10)
            return row

        semaphore = asyncio.Semaphore(self.max_parallel)

        async def safe_process(s):
            async with semaphore:
                return await process_slide(s)

        tasks = [safe_process(s) for s in slides_info]
        self.generated_audio = await asyncio.gather(*tasks)
        return self.generated_audio

    def generate_audio_sync(self, slides_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Synchronous wrapper."""
        return asyncio.run(self.generate_all_audio(slides_info))
