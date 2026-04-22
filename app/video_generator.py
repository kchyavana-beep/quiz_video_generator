"""Video generation module - combines slides and audio into final video"""
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
from moviepy.video.VideoClip import ImageClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import CompositeAudioClip
from moviepy.video.compositing.CompositeVideoClip import CompositeVideoClip
from moviepy.video.compositing.CompositeVideoClip import concatenate_videoclips
from pydub import AudioSegment


class VideoGenerator:
    def __init__(self, output_dir: str = "output/video", fps: int = 24, tick_audio_path: str = "tick.mp3"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.fps = fps
        self.tick_audio_path = Path(tick_audio_path)

    def _create_timer_bar_clip(self, total_duration: float, width: int = 1920, height: int = 18, y_pos: int = 1020):
        def make_frame(t):
            frame = np.zeros((1080, 1920, 4), dtype=np.uint8)
            progress = max(0, min(1, 1 - (t / total_duration)))
            current_width = int(width * progress)

            # Background rail
            frame[y_pos:y_pos + height, 0:width] = [70, 70, 70, 180]

            # Active bar
            frame[y_pos:y_pos + height, 0:current_width] = [255, 80, 80, 255]
            return frame

        return VideoClip(make_frame, duration=total_duration).set_position((0, 0))

    def _build_pause_tick_audio(self, pause_duration: int, temp_audio_path: Path) -> Path | None:
        if not self.tick_audio_path.exists():
            return None

        tick = AudioSegment.from_file(str(self.tick_audio_path))
        target = AudioSegment.silent(duration=0)

        while len(target) < pause_duration * 1000:
            target += tick

        target = target[:pause_duration * 1000]
        target.export(str(temp_audio_path), format="mp3")
        return temp_audio_path

    def generate_video(
        self,
        slides_info: List[Dict[str, Any]],
        audio_info: List[Dict[str, Any]],
        output_filename: str = "quiz_video.mp4"
    ) -> Dict[str, Any]:

        video_clips = []
        temp_files = []

        audio_map = {a["slide_index"]: a for a in audio_info}

        for slide in slides_info:
            slide_idx = slide["index"]
            audio_data = audio_map.get(slide_idx, {})
            img_clip = ImageClip(slide["path"])

            slide_type = slide["type"]
            voice_audio_path = audio_data.get("audio_path")
            voice_duration = float(audio_data.get("audio_duration", 3.0))

            if slide_type == "question":
                pause_duration = int(audio_data.get("pause_duration", slide.get("pause_duration", 10)))
                total_duration = voice_duration + pause_duration

                base_clip = img_clip.set_duration(total_duration)

                audio_layers = []
                if voice_audio_path and Path(voice_audio_path).exists():
                    voice_clip = AudioFileClip(voice_audio_path).set_start(0)
                    audio_layers.append(voice_clip)

                temp_tick_path = self.output_dir / f"tick_pause_{slide_idx:03d}.mp3"
                tick_path = self._build_pause_tick_audio(pause_duration, temp_tick_path)
                if tick_path and Path(tick_path).exists():
                    temp_files.append(str(tick_path))
                    tick_clip = AudioFileClip(str(tick_path)).set_start(voice_duration).volumex(0.45)
                    audio_layers.append(tick_clip)

                overlays = [base_clip]

                timer_bar = self._create_timer_bar_clip(total_duration=pause_duration).set_start(voice_duration)
                overlays.append(timer_bar)

                final_clip = CompositeVideoClip(overlays, size=img_clip.size)

                if audio_layers:
                    final_audio = CompositeAudioClip(audio_layers)
                    final_clip = final_clip.set_audio(final_audio)

                video_clips.append(final_clip)

            else:
                total_duration = voice_duration + 1.0
                base_clip = img_clip.set_duration(total_duration)

                if voice_audio_path and Path(voice_audio_path).exists():
                    voice_clip = AudioFileClip(voice_audio_path)
                    base_clip = base_clip.set_audio(voice_clip)

                video_clips.append(base_clip)

        final_video = concatenate_videoclips(video_clips, method="compose")
        output_path = self.output_dir / output_filename

        final_video.write_videofile(
            str(output_path),
            fps=self.fps,
            codec="libx264",
            audio_codec="aac",
            temp_audiofile=str(self.output_dir / "temp_audio.m4a"),
            remove_temp=True,
            verbose=False,
            logger=None
        )

        total_duration = final_video.duration

        final_video.close()
        for clip in video_clips:
            clip.close()

        for f in temp_files:
            try:
                Path(f).unlink(missing_ok=True)
            except Exception:
                pass

        return {
            "output_path": str(output_path),
            "duration": total_duration,
            "num_slides": len(slides_info),
            "fps": self.fps,
            "resolution": "1920x1080"
        }