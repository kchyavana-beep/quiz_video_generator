import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from app.agent import QuizVideoAgent, AgentConfig


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Path to input quiz JSON")
    parser.add_argument("--theme", default="classic", choices=["classic", "modern", "neon"])
    parser.add_argument("--voice", default="male_india", choices=[
        "male_india", "female_india", "male_us", "female_us", "male_uk", "female_uk"
    ])
    args = parser.parse_args()

    config = AgentConfig(
        theme=args.theme,
        voice=args.voice,
        output_base_dir="output",
        logo_path="logo.png",
        mascot_path="quiz_bull.png",
        tick_audio_path="tick.mp3"
    )

    agent = QuizVideoAgent(config)
    agent.set_progress_callback(lambda msg, pct: print(f"[{pct:>3.0f}%] {msg}"))
    result = agent.run_from_file(args.input)

    if result.success:
        print("\nSuccess")
        print("Run folder:", result.run_dir)
        print("Video:", result.video_info.get("output_path"))
    else:
        print("\nFailed")
        print(result.message)
        for e in result.errors:
            print("-", e)


if __name__ == "__main__":
    main()
