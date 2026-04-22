"""Video generation module - combines slides and audio into final video"""

from pathlib import Path
from typing import List, Dict, Any
from moviepy.video.VideoClip import ImageClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import CompositeAudioClip
from moviepy.video.compositing.CompositeVideoClip import CompositeVideoClip
from moviepy.video.compositing.CompositeVideoClip import concatenate_videoclips
from pydub import AudioSegment
import numpy as np


class VideoGenerator:
    def __init__(self, output_dir: str = "output/videos"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.fps = 24
    
    def generate_video(
        self,
        slides_info: List[Dict[str, Any]],
        audio_info: List[Dict[str, Any]],
        output_filename: str = "quiz_video.mp4"
    ) -> Dict[str, Any]:
        """
        Generate final video combining slides and audio.
        
        For question slides: show slide + play audio + add pause for guessing
        For other slides: show slide for audio duration + small buffer
        """
        
        video_clips = []
        
        # Create a mapping of slide index to audio info
        audio_map = {a["slide_index"]: a for a in audio_info}
        
        for slide in slides_info:
            slide_idx = slide["index"]
            audio_data = audio_map.get(slide_idx, {})
            
            # Load the slide image
            img_clip = ImageClip(slide["path"])
            
            # Calculate duration
            audio_duration = audio_data.get("audio_duration", 3.0)
            
            if slide["type"] == "question":
                # Question: audio duration + pause for thinking
                pause_duration = audio_data.get("pause_duration", slide.get("pause_duration", 10))
                total_duration = audio_duration + pause_duration
            else:
                # Other slides: audio duration + 1 second buffer
                total_duration = audio_duration + 1.0
            
            # Set the duration for the image clip
            img_clip = img_clip.with_duration(total_duration)
            
            # Add audio if available
            if audio_data.get("audio_path") and Path(audio_data["audio_path"]).exists():
                audio_clip = AudioFileClip(audio_data["audio_path"])
                img_clip = img_clip.with_audio(audio_clip)
            
            video_clips.append(img_clip)
        
        # Concatenate all clips
        final_video = concatenate_videoclips(video_clips, method="compose")
        
        # Output path
        output_path = self.output_dir / output_filename
        
        # Write the video file
        final_video.write_videofile(
            str(output_path),
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            #verbose=False,
            logger=None
        )
        
        # Clean up
        final_video.close()
        for clip in video_clips:
            clip.close()
        
        # Return video info
        return {
            "output_path": str(output_path),
            "duration": sum(c.duration for c in video_clips),
            "num_slides": len(slides_info),
            "resolution": "1920x1080",
            "fps": self.fps
        }
    
    def generate_video_with_countdown(
        self,
        slides_info: List[Dict[str, Any]],
        audio_info: List[Dict[str, Any]],
        output_filename: str = "quiz_video.mp4"
    ) -> Dict[str, Any]:
        """
        Alternative: Generate video with visible countdown timer during question pauses.
        (More complex implementation - basic version for now)
        """
        # For simplicity, use the basic generation
        # A full implementation would overlay countdown numbers during pause
        return self.generate_video(slides_info, audio_info, output_filename)
