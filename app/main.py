import streamlit as st
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.agent import QuizVideoAgent, AgentConfig
from app.slide_generator import THEMES
from app.audio_generator import VOICES

from pydub.utils import which
from pydub import AudioSegment

AudioSegment.converter = which("ffmpeg")

st.set_page_config(page_title="Quizer Bull Video Generator", page_icon="🎬", layout="wide")


def main():
    st.title("🎬 Quizer Bull Video Generator")
    st.write("Generate quiz videos from JSON with logo, mascot, Indian voices, and timer bar.")

    with st.sidebar:
        st.header("Configuration")

        selected_theme = st.selectbox(
            "Theme",
            list(THEMES.keys()),
            index=0
        )

        voice_options = ["male_india", "female_india", "male_us", "female_us", "male_uk", "female_uk"]
        voice_labels = {
            "male_india": "🇮🇳 Male Indian",
            "female_india": "🇮🇳 Female Indian",
            "male_us": "🇺🇸 Male US",
            "female_us": "🇺🇸 Female US",
            "male_uk": "🇬🇧 Male UK",
            "female_uk": "🇬🇧 Female UK",
            "male_au": "🇦🇺 Male Australian",
            "female_au": "🇦🇺 Female Australian"
        }
        selected_voice = st.selectbox(
            "Voice",
            voice_options,
            index=0,
            format_func=lambda x: voice_labels.get(x, x)
        )

        st.info("Static assets read from project root:\n- logo.png\n- quiz_bull.png\n- tick.mp3")

    uploaded_file = st.file_uploader("Upload quiz JSON", type=["json"])

    quiz_data = None
    if uploaded_file:
        try:
            quiz_data = json.load(uploaded_file)
            st.success("Quiz JSON loaded successfully.")
        except Exception as e:
            st.error(f"Invalid JSON: {e}")

    if quiz_data:
        st.subheader("Preview")
        st.write(f"**Title:** {quiz_data.get('title', 'Untitled')}")
        st.write(f"**Questions:** {len(quiz_data.get('questions', []))}")

        with st.expander("Show questions"):
            for q in quiz_data.get("questions", []):
                st.write(f"Q{q.get('id')}: {q.get('question')}")
                st.write(f"Answer: {q.get('answer')}")
                st.write(f"Pause: {q.get('pause_duration', 10)} sec")
                st.divider()

        if st.button("Generate Video", type="primary"):
            progress_bar = st.progress(0)
            status = st.empty()

            def cb(msg, pct):
                progress_bar.progress(int(pct))
                status.text(msg)

            config = AgentConfig(
                theme=selected_theme,
                voice=selected_voice,
                output_base_dir="output",
                logo_path="logo.png",
                mascot_path="quiz_bull.png",
                tick_audio_path="tick.mp3"
            )

            agent = QuizVideoAgent(config)
            agent.set_progress_callback(cb)

            result = agent.run(quiz_data)

            if result.success:
                st.success(result.message)
                st.write(f"**Run folder:** `{result.run_dir}`")
                st.write(f"**Final video:** `{result.video_info.get('output_path')}`")

                video_path = result.video_info.get("output_path")
                if video_path and Path(video_path).exists():
                    st.video(video_path)
                    with open(video_path, "rb") as f:
                        st.download_button(
                            "Download Video",
                            f,
                            file_name=Path(video_path).name,
                            mime="video/mp4"
                        )
            else:
                st.error(result.message)
                for err in result.errors:
                    st.error(err)


if __name__ == "__main__":
    main()
