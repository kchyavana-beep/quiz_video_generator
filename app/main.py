"""Streamlit frontend for Quiz Video Generator"""

import streamlit as st
import json
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.agent import QuizVideoAgent, AgentConfig
from app.slide_generator import THEMES
from app.audio_generator import VOICES


# Page configuration
st.set_page_config(
    page_title="Quiz Video Generator",
    page_icon="🎬",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .status-success {
        background-color: #C8E6C9;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4CAF50;
    }
    .status-error {
        background-color: #FFCDD2;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #F44336;
    }
    .step-card {
        background-color: #F5F5F5;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


def main():
    st.markdown('<div class="main-header">🎬 Quiz Video Generator</div>', unsafe_allow_html=True)
    st.markdown("Generate engaging quiz videos from JSON with custom themes and voiceovers.")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Theme selection
        st.subheader("🎨 Slide Theme")
        theme_options = list(THEMES.keys())
        selected_theme = st.selectbox(
            "Choose theme",
            theme_options,
            format_func=lambda x: x.title()
        )
        
        # Voice selection
        st.subheader("🎙️ Voice")
        voice_options = list(VOICES.keys())
        voice_labels = {
            "male_us": "🇺🇸 Male (US)",
            "female_us": "🇺🇸 Female (US)",
            "male_uk": "🇬🇧 Male (UK)",
            "female_uk": "🇬🇧 Female (UK)",
            "male_au": "🇦🇺 Male (AU)",
            "female_au": "🇦🇺 Female (AU)"
        }
        selected_voice = st.selectbox(
            "Choose voice",
            voice_options,
            format_func=lambda x: voice_labels.get(x, x)
        )
        
        st.divider()
        
        # Theme preview
        st.subheader("Theme Preview")
        theme_descriptions = {
            "classic": "Clean blue professional look with green accents",
            "modern": "Purple/pink gradient with sleek design",
            "neon": "Dark background with bright neon colors"
        }
        st.info(theme_descriptions.get(selected_theme, ""))
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📤 Upload Quiz JSON")
        
        uploaded_file = st.file_uploader(
            "Drop your quiz JSON file here",
            type=['json'],
            help="Upload a JSON file with quiz questions and answers"
        )
        
        # Or paste JSON
        with st.expander("📝 Or paste JSON directly"):
            json_text = st.text_area(
                "Paste your JSON here",
                height=300,
                placeholder='{\n  "title": "My Quiz",\n  "questions": [...]\n}'
            )
        
        # Sample data button
        if st.button("📋 Load Sample Quiz"):
            sample_path = Path(__file__).parent.parent / "sample_data" / "sample_quiz.json"
            if sample_path.exists():
                with open(sample_path, 'r') as f:
                    st.session_state['sample_json'] = f.read()
                st.rerun()
    
    with col2:
        st.header("👀 Preview")
        
        # Load JSON for preview
        quiz_data = None
        
        if uploaded_file:
            try:
                quiz_data = json.load(uploaded_file)
                uploaded_file.seek(0)  # Reset for later use
            except json.JSONDecodeError as e:
                st.error(f"Invalid JSON: {e}")
        elif json_text.strip():
            try:
                quiz_data = json.loads(json_text)
            except json.JSONDecodeError as e:
                st.error(f"Invalid JSON: {e}")
        elif 'sample_json' in st.session_state:
            try:
                quiz_data = json.loads(st.session_state['sample_json'])
                json_text = st.session_state['sample_json']
            except:
                pass
        
        if quiz_data:
            st.success(f"✅ Valid JSON loaded")
            
            # Show preview
            st.subheader(quiz_data.get('title', 'Untitled Quiz'))
            
            if quiz_data.get('introduction'):
                st.write(f"**Intro:** {quiz_data['introduction'][:100]}...")
            
            questions = quiz_data.get('questions', [])
            st.write(f"**Questions:** {len(questions)}")
            
            with st.expander("View all questions"):
                for q in questions:
                    st.markdown(f"""
                    **Q{q.get('id', '?')}:** {q.get('question', 'N/A')}  
                    **A:** {q.get('answer', 'N/A')}  
                    *Pause: {q.get('pause_duration', 10)}s*
                    """)
                    st.divider()
    
    st.divider()
    
    # Generation section
    st.header("🚀 Generate Video")
    
    if quiz_data:
        col_gen1, col_gen2 = st.columns([2, 1])
        
        with col_gen1:
            if st.button("🎬 Generate Quiz Video", type="primary", use_container_width=True):
                # Create progress elements
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Progress callback
                def update_progress(message: str, progress: float):
                    progress_bar.progress(int(progress))
                    status_text.text(message)
                
                # Configure and run agent
                config = AgentConfig(
                    theme=selected_theme,
                    voice=selected_voice,
                    output_base_dir="output"
                )
                
                agent = QuizVideoAgent(config)
                agent.set_progress_callback(update_progress)
                
                with st.spinner("Generating your quiz video..."):
                    result = agent.run(quiz_data)
                
                # Display results
                if result.success:
                    st.markdown("""
                    <div class="status-success">
                        <h3>✅ Video Generated Successfully!</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Video info
                    st.subheader("📊 Generation Summary")
                    
                    info_col1, info_col2, info_col3 = st.columns(3)
                    with info_col1:
                        st.metric("Slides", len(result.slides_info))
                    with info_col2:
                        st.metric("Audio Files", len(result.audio_info))
                    with info_col3:
                        if result.video_info:
                            duration = result.video_info.get('duration', 0)
                            st.metric("Duration", f"{duration:.1f}s")
                    
                    # Download button
                    if result.video_info and Path(result.video_info['output_path']).exists():
                        with open(result.video_info['output_path'], 'rb') as f:
                            st.download_button(
                                "⬇️ Download Video",
                                f,
                                file_name=Path(result.video_info['output_path']).name,
                                mime="video/mp4",
                                use_container_width=True
                            )
                    
                    # Validation details
                    with st.expander("📋 Validation Details"):
                        for step, info in result.validation_results.items():
                            if isinstance(info, dict):
                                icon = "✅" if info.get('valid') else "❌"
                                st.write(f"{icon} **{step.title()}:** {info.get('message', 'N/A')}")
                
                else:
                    st.markdown(f"""
                    <div class="status-error">
                        <h3>❌ Generation Failed</h3>
                        <p>{result.message}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if result.errors:
                        st.subheader("Errors")
                        for err in result.errors:
                            st.error(err)
        
        with col_gen2:
            st.info(f"""
            **Selected Options:**
            - Theme: {selected_theme.title()}
            - Voice: {voice_labels.get(selected_voice, selected_voice)}
            """)
    
    else:
        st.warning("👆 Please upload or paste a quiz JSON file to begin.")
    
    # Footer
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.9rem;">
        Quiz Video Generator v1.0 | Built with Streamlit & MoviePy
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
