from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import subprocess
from pydub import AudioSegment

from moviepy.video.VideoClip import ImageClip, VideoClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import CompositeAudioClip
from moviepy.video.compositing.CompositeVideoClip import CompositeVideoClip
from moviepy.video.compositing.CompositeVideoClip import concatenate_videoclips


class VideoGenerator:
    """Generates segmented videos and merges them to avoid sync drift."""
    def __init__(self, output_dir="output/video", fps=24, tick_audio_path="tick.mp3"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.fps = fps
        self.tick_audio_path = Path(tick_audio_path)

    # ---------------- create red timer bar overlay -------------
    def _create_timer_bar_clip(self, total_duration: float, size=(1920, 1080), bar_height=18, y_pos=1020):
        w, h = size

        def make_frame(t):
            frame = np.zeros((h, w, 3), dtype=np.uint8)
            progress = max(0, min(1, 1 - (t / total_duration)))
            cur_w = int(w * progress)
            frame[y_pos:y_pos + bar_height, 0:w] = [60, 60, 60]
            frame[y_pos:y_pos + bar_height, 0:cur_w] = [255, 60, 60]
            return frame

        return VideoClip(make_frame, duration=total_duration)

    # ---------------- reuse tick, not regenerate ----------------
    def _overlay_tick(self, pause_dur: int, out_path: Path):
        if not self.tick_audio_path.exists():
            return None
        tick = AudioSegment.from_file(str(self.tick_audio_path))
        total = AudioSegment.silent(duration=pause_dur * 1000)
        # overlay tick every second
        for t in range(0, pause_dur * 1000, 1000):
            total = total.overlay(tick, position=t)
        total.export(out_path, format="mp3")
        return out_path

    # ---------------- one segment generation ----------------
    def _generate_segment(self, slides, audio_info, part_path):
        tmp_audio = []
        clips = []
        audio_map = {x["slide_index"]: x for x in audio_info}

        for slide in slides:
            idx = slide["index"]
            slide_type = slide["type"]
            s_img = ImageClip(slide["path"])
            frame_size = s_img.size
            ainfo = audio_map.get(idx, {})
            voice_path = ainfo.get("audio_path")
            voice_dur = float(ainfo.get("audio_duration", 3.0))
            total_dur = voice_dur + (ainfo.get("pause_duration", 10) if slide_type == "question" else 1.0)
            clip = s_img.with_duration(total_dur)

            # voice
            layers = []
            if voice_path and Path(voice_path).exists():
                vclip = AudioFileClip(voice_path).with_start(0)
                layers.append(vclip)

            # timer + tick for questions
            if slide_type == "question":
                pause_dur = int(ainfo.get("pause_duration", 10))
                timer = self._create_timer_bar_clip(pause_dur, size=frame_size).with_start(voice_dur)
                clip = CompositeVideoClip([clip, timer], size=frame_size)

                tick_tmp = self.output_dir / f"tick_{idx:03d}.mp3"
                tick_path = self._overlay_tick(pause_dur, tick_tmp)
                if tick_path and Path(tick_path).exists():
                    tickclip = AudioFileClip(str(tick_path)).with_start(voice_dur).with_volume_scaled(0.4)
                    layers.append(tickclip)
                    tmp_audio.append(tick_path)

            if layers:
                clip = clip.with_audio(CompositeAudioClip(layers))
            clips.append(clip)

        # concatenate
        video = concatenate_videoclips(clips, method="compose")
        video.write_videofile(
            str(part_path),
            fps=self.fps,
            codec="libx264",
            audio_codec="aac",
            temp_audiofile=str(self.output_dir / "temp_audio.m4a"),
            remove_temp=True,
            logger=None,
            ffmpeg_params=["-avoid_negative_ts", "make_zero"]
        )

        dur = video.duration
        try:
            video.close()
        except Exception:
            pass
        for c in clips:
            try:
                c.close()
            except Exception:
                pass
        for f in tmp_audio:
            Path(f).unlink(missing_ok=True)
        return dur

    # ---------------- split list into fixed-size chunks ----------
    def _chunks(self, items, n):
        for i in range(0, len(items), n):
            yield items[i:i + n]

    # ---------------- main public segmented generator -------------
    def generate_video_segmented(self, slides, audio, output_filename="quiz_final.mp4", questions_per_part=5):
        parts_dir = self.output_dir / "parts"
        parts_dir.mkdir(exist_ok=True, parents=True)

        # group slides by question groups
        all_parts = []
        chunk_size = questions_per_part * 2  # question+answer
        for i, group in enumerate(self._chunks(slides, chunk_size), 1):
            part_path = parts_dir / f"part_{i:02d}.mp4"
            self._generate_segment(group, audio, part_path)
            all_parts.append(str(part_path))

        # merge with ffmpeg concat
        list_file = parts_dir / "parts.txt"
        with open(list_file, "w", encoding="utf-8") as f:
            for p in all_parts:
                f.write(f"file '{Path(p).name}'\n")

        final_path = self.output_dir / output_filename
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", str(list_file),
                "-c", "copy",
                str(final_path)
            ],
            check=True
        )

        return {
            "output_path": str(final_path),
            "parts": all_parts,
            "num_parts": len(all_parts),
            "resolution": "1920x1080",
            "fps": self.fps
        }
