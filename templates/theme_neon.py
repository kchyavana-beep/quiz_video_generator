"""Neon Quiz Theme - Dark with bright accents"""

from PIL import Image, ImageDraw, ImageFont
from typing import Optional


class NeonTheme:
    name = "Neon"
    
    # Colors
    BACKGROUND = (15, 15, 35)         # Dark blue-black
    NEON_CYAN = (0, 255, 255)
    NEON_PINK = (255, 0, 255)
    NEON_GREEN = (57, 255, 20)
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 180, 200)
    
    WIDTH = 1920
    HEIGHT = 1080
    
    @classmethod
    def get_font(cls, size: int, bold: bool = False):
        try:
            if bold:
                return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except:
            try:
                return ImageFont.truetype("arial.ttf", size)
            except:
                return ImageFont.load_default()

    # CHANGED: added _make_canvas helper — returns custom bg or solid dark fill
    @classmethod
    def _make_canvas(cls, bg_image: Optional[Image.Image]) -> Image.Image:
        if bg_image is not None:
            return bg_image.copy().convert("RGB")
        return Image.new("RGB", (cls.WIDTH, cls.HEIGHT), cls.BACKGROUND)

    @classmethod
    def _draw_neon_box(cls, draw, coords, color, width=3):
        """Draw a glowing neon-style box"""
        x1, y1, x2, y2 = coords
        # Outer glow
        for i in range(3, 0, -1):
            alpha_color = tuple(c // (4-i) for c in color)
            draw.rounded_rectangle([x1-i*2, y1-i*2, x2+i*2, y2+i*2], 
                                   radius=20, outline=alpha_color, width=2)
        # Main border
        draw.rounded_rectangle(coords, radius=15, outline=color, width=width)
    
    @classmethod
    def create_intro_slide(cls, title: str, intro_text: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Title with neon glow effect
        title_font = cls.get_font(85, bold=True)
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        x_pos = (cls.WIDTH - title_width) // 2
        
        # Glow layers
        draw.text((x_pos, 200), title, fill=cls.NEON_CYAN, font=title_font)
        
        # Neon box for intro
        cls._draw_neon_box(draw, [150, 380, cls.WIDTH-150, 750], cls.NEON_PINK)
        
        intro_font = cls.get_font(40)
        cls._draw_wrapped_text(draw, intro_text, intro_font, 
                               cls.TEXT_PRIMARY, 200, 420, cls.WIDTH - 400)
        
        return img
    
    @classmethod
    def create_question_slide(cls, question_num: int, question: str,
                              bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Question number with neon
        num_font = cls.get_font(60, bold=True)
        draw.text((100, 80), f"#{question_num}", fill=cls.NEON_GREEN, font=num_font)
        
        # Question in neon box
        cls._draw_neon_box(draw, [100, 280, cls.WIDTH-100, 700], cls.NEON_CYAN)
        
        question_font = cls.get_font(55)
        cls._draw_wrapped_text(draw, question, question_font, 
                               cls.TEXT_PRIMARY, 150, 350, cls.WIDTH - 300)
        
        # Timer effect
        timer_font = cls.get_font(50)
        draw.text((cls.WIDTH//2 - 120, 820), "⏰ THINK! ⏰", 
                  fill=cls.NEON_PINK, font=timer_font)
        
        return img
    
    @classmethod
    def create_answer_slide(cls, question_num: int, question: str, answer: str,
                            bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Small question reference
        q_font = cls.get_font(32)
        draw.text((100, 80), f"Q{question_num}: {question[:60]}...", 
                  fill=cls.TEXT_SECONDARY, font=q_font)
        
        # Answer reveal with neon
        cls._draw_neon_box(draw, [80, 300, cls.WIDTH-80, 850], cls.NEON_GREEN, width=5)
        
        label_font = cls.get_font(55, bold=True)
        draw.text((150, 340), "⚡ ANSWER ⚡", fill=cls.NEON_GREEN, font=label_font)
        
        answer_font = cls.get_font(60, bold=True)
        cls._draw_wrapped_text(draw, answer, answer_font, 
                               cls.TEXT_PRIMARY, 150, 480, cls.WIDTH - 300)
        
        return img
    
    @classmethod
    def create_subscribe_slide(cls, message: str,
                               bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        title_font = cls.get_font(70, bold=True)
        draw.text((cls.WIDTH//2 - 350, 180), "🔥 SUBSCRIBE 🔥", 
                  fill=cls.NEON_PINK, font=title_font)
        
        cls._draw_neon_box(draw, [150, 350, cls.WIDTH-150, 800], cls.NEON_CYAN)
        
        msg_font = cls.get_font(45)
        cls._draw_wrapped_text(draw, message, msg_font, 
                               cls.TEXT_PRIMARY, 200, 420, cls.WIDTH - 400)
        
        return img
    
    @classmethod
    def create_outro_slide(cls, message: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        title_font = cls.get_font(90, bold=True)
        draw.text((cls.WIDTH//2 - 280, 250), "THANKS! 🙏", 
                  fill=cls.NEON_CYAN, font=title_font)
        
        msg_font = cls.get_font(48)
        cls._draw_wrapped_text(draw, message, msg_font, 
                               cls.TEXT_PRIMARY, 200, 480, cls.WIDTH - 400)
        
        return img
    
    @classmethod
    def _draw_wrapped_text(cls, draw, text: str, font, color, x: int, y: int, max_width: int):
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
