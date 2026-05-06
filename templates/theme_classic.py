"""Classic Quiz Theme - Clean and Professional"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from typing import Optional


class ClassicTheme:
    name = "Classic"
    
    # Colors
    BACKGROUND = (41, 128, 185)      # Blue
    TEXT_PRIMARY = (255, 255, 255)   # White
    TEXT_SECONDARY = (236, 240, 241) # Light gray
    ACCENT = (46, 204, 113)          # Green
    QUESTION_BG = (52, 73, 94)       # Dark blue-gray
    ANSWER_BG = (39, 174, 96)        # Green
    
    # Dimensions
    WIDTH = 1920
    HEIGHT = 1080
    
    @classmethod
    def get_font(cls, size: int, bold: bool = False):
        """Get font - uses default if custom not available"""
        try:
            if bold:
                return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except:
            try:
                if bold:
                    return ImageFont.truetype("arial.ttf", size)
                return ImageFont.truetype("arial.ttf", size)
            except:
                return ImageFont.load_default()

    # CHANGED: added bg_image=None parameter to all create_* methods.
    # If bg_image is provided (a PIL Image already resized to WIDTH×HEIGHT), it is
    # used as the canvas instead of a solid-colour fill.  All text/decoration layers
    # are drawn on top exactly as before.
    @classmethod
    def _make_canvas(cls, bg_image: Optional[Image.Image]) -> Image.Image:
        """Return a fresh canvas: custom background if provided, else solid fill."""
        if bg_image is not None:
            return bg_image.copy().convert("RGB")
        return Image.new("RGB", (cls.WIDTH, cls.HEIGHT), cls.BACKGROUND)

    @classmethod
    def create_intro_slide(cls, title: str, intro_text: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        """Create introduction slide"""
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Title
        title_font = cls.get_font(80, bold=True)
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        draw.text(((cls.WIDTH - title_width) // 2, 200), title, 
                  fill=cls.TEXT_PRIMARY, font=title_font)
        
        # Intro text - word wrap
        intro_font = cls.get_font(40)
        cls._draw_wrapped_text(draw, intro_text, intro_font, 
                               cls.TEXT_SECONDARY, 150, 400, cls.WIDTH - 300)
        
        # Decorative line
        draw.rectangle([300, 350, cls.WIDTH - 300, 355], fill=cls.ACCENT)
        
        return img
    
    @classmethod
    def create_question_slide(cls, question_num: int, question: str,
                              bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        """Create question slide"""
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Question number badge
        badge_font = cls.get_font(50, bold=True)
        badge_text = f"Question {question_num}"
        draw.rounded_rectangle([50, 50, 350, 120], radius=20, fill=cls.ACCENT)
        draw.text((80, 60), badge_text, fill=cls.TEXT_PRIMARY, font=badge_font)
        
        # Question box
        draw.rounded_rectangle([100, 300, cls.WIDTH - 100, 700], 
                               radius=30, fill=cls.QUESTION_BG)
        
        # Question text
        question_font = cls.get_font(55)
        cls._draw_wrapped_text(draw, question, question_font, 
                               cls.TEXT_PRIMARY, 150, 380, cls.WIDTH - 300)
        
        # Timer hint
        hint_font = cls.get_font(35)
        draw.text((cls.WIDTH // 2 - 200, 800), "⏱ Time to think...", 
                  fill=cls.TEXT_SECONDARY, font=hint_font)
        
        return img
    
    @classmethod
    def create_answer_slide(cls, question_num: int, question: str, answer: str,
                            bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        """Create answer reveal slide"""
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Question number badge
        badge_font = cls.get_font(40, bold=True)
        badge_text = f"Question {question_num}"
        draw.rounded_rectangle([50, 50, 300, 110], radius=15, fill=cls.QUESTION_BG)
        draw.text((70, 60), badge_text, fill=cls.TEXT_PRIMARY, font=badge_font)
        
        # Question (smaller)
        question_font = cls.get_font(40)
        cls._draw_wrapped_text(draw, question, question_font, 
                               cls.TEXT_SECONDARY, 100, 180, cls.WIDTH - 200)
        
        # Answer box
        draw.rounded_rectangle([100, 450, cls.WIDTH - 100, 850], 
                               radius=30, fill=cls.ANSWER_BG)
        
        # Answer label
        label_font = cls.get_font(45, bold=True)
        draw.text((150, 480), "✓ ANSWER:", fill=cls.TEXT_PRIMARY, font=label_font)
        
        # Answer text
        answer_font = cls.get_font(55, bold=True)
        cls._draw_wrapped_text(draw, answer, answer_font, 
                               cls.TEXT_PRIMARY, 150, 580, cls.WIDTH - 300)
        
        return img
    
    @classmethod
    def create_subscribe_slide(cls, message: str,
                               bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        """Create subscribe/like reminder slide"""
        # CHANGED: if no custom bg use accent colour, else use supplied image
        img = bg_image.copy().convert("RGB") if bg_image is not None else Image.new("RGB", (cls.WIDTH, cls.HEIGHT), cls.ACCENT)
        draw = ImageDraw.Draw(img)
        
        # Big subscribe icon placeholder
        title_font = cls.get_font(80, bold=True)
        draw.text((cls.WIDTH // 2 - 300, 200), "👍 SUBSCRIBE 🔔", 
                  fill=cls.TEXT_PRIMARY, font=title_font)
        
        # Message
        msg_font = cls.get_font(45)
        cls._draw_wrapped_text(draw, message, msg_font, 
                               cls.TEXT_PRIMARY, 150, 400, cls.WIDTH - 300)
        
        return img
    
    @classmethod
    def create_outro_slide(cls, message: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        """Create thank you/outro slide"""
        # CHANGED: if no custom bg use QUESTION_BG colour, else use supplied image
        img = bg_image.copy().convert("RGB") if bg_image is not None else Image.new("RGB", (cls.WIDTH, cls.HEIGHT), cls.QUESTION_BG)
        draw = ImageDraw.Draw(img)
        
        # Thank you
        title_font = cls.get_font(90, bold=True)
        draw.text((cls.WIDTH // 2 - 350, 300), "THANK YOU!", 
                  fill=cls.ACCENT, font=title_font)
        
        # Message
        msg_font = cls.get_font(45)
        cls._draw_wrapped_text(draw, message, msg_font, 
                               cls.TEXT_PRIMARY, 150, 500, cls.WIDTH - 300)
        
        return img
    
    @classmethod
    def _draw_wrapped_text(cls, draw, text: str, font, color, x: int, y: int, max_width: int):
        """Draw text with word wrapping"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        line_height = font.size + 15
        for i, line in enumerate(lines):
            draw.text((x, y + i * line_height), line, fill=color, font=font)
