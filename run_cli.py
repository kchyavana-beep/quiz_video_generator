#!/usr/bin/env python
"""Command-line interface for Quiz Video Generator"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.agent import QuizVideoAgent, AgentConfig


def main():
    parser = argparse.ArgumentParser(description="Generate quiz videos from JSON")
    parser.add_argument("input", help="Path to quiz JSON file")
    parser.add_argument("--theme", choices=["classic", "modern", "neon"], 
                        default="classic", help="Slide theme")
    parser.add_argument("--voice", choices=["male_us", "female_us", "male_uk", 
                                            "female_uk", "male_au", "female_au"],
                        default="male_us", help="Voiceover voice")
    parser.add_argument("--output", default="output", help="Output directory")
    
    args = parser.parse_args()
    
    # Load JSON
    try:
        with open(args.input, 'r') as f:
            quiz_data = json.load(f)
    except Exception as e:
        print(f"Error loading {args.input}: {e}")
        sys.exit(1)
    
    # Configure and run
    config = AgentConfig(
        theme=args.theme,
        voice=args.voice,
        output_base_dir=args.output
    )
    
    agent = QuizVideoAgent(config)
    agent.set_progress_callback(lambda msg, pct: print(f"[{pct:3.0f}%] {msg}"))
    
    print(f"\n🎬 Generating quiz video...")
    print(f"   Theme: {args.theme}")
    print(f"   Voice: {args.voice}\n")
    
    result = agent.run(quiz_data)
    
    if result.success:
        print(f"\n✅ Video generated: {result.video_info['output_path']}")
    else:
        print(f"\n❌ Generation failed: {result.message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
