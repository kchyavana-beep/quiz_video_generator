"""Modern Quiz Theme - Sleek gradient style"""

from PIL import Image, ImageDraw, ImageFont
from typing import Optional


class ModernTheme:
    name = "Modern"
    
    # Colors - Purple/Pink gradient feel
    BACKGROUND_TOP = (102, 51, 153)    # Purple
    BACKGROUND_BOT = (255, 102, 178)   # Pink
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (230, 230, 250)
    ACCENT = (255, 215, 0)              # Gold
    BOX_BG = (0, 0, 0, 180)             # Semi-transparent black
    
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
    
    @classmethod
    def _create_gradient_bg(cls) -> Image.Image:
        """Create gradient background"""
        img = Image.new('RGB', (cls.WIDTH, cls.HEIGHT))
        for y in range(cls.HEIGHT):
            ratio = y / cls.HEIGHT
            r = int(cls.BACKGROUND_TOP[0] * (1 - ratio) + cls.BACKGROUND_BOT[0] * ratio)
            g = int(cls.BACKGROUND_TOP[1] * (1 - ratio) + cls.BACKGROUND_BOT[1] * ratio)
            b = int(cls.BACKGROUND_TOP[2] * (1 - ratio) + cls.BACKGROUND_BOT[2] * ratio)
            for x in range(cls.WIDTH):
                img.putpixel((x, y), (r, g, b))
        return img

    # CHANGED: added _make_canvas helper — returns custom bg or generated gradient
    @classmethod
    def _make_canvas(cls, bg_image: Optional[Image.Image]) -> Image.Image:
        if bg_image is not None:
            return bg_image.copy().convert("RGB")
        return cls._create_gradient_bg()

    @classmethod
    def create_intro_slide(cls, title: str, intro_text: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Title with shadow effect
        title_font = cls.get_font(85, bold=True)
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        x_pos = (cls.WIDTH - title_width) // 2
        
        # Shadow
        draw.text((x_pos + 3, 203), title, fill=(0, 0, 0), font=title_font)
        draw.text((x_pos, 200), title, fill=cls.ACCENT, font=title_font)
        
        # Intro box
        draw.rounded_rectangle([150, 380, cls.WIDTH - 150, 750], 
                               radius=25, fill=(30, 30, 30))
        
        intro_font = cls.get_font(42)
        cls._draw_wrapped_text(draw, intro_text, intro_font, 
                               cls.TEXT_PRIMARY, 200, 420, cls.WIDTH - 400)
        
        return img
    
    @classmethod
    def create_question_slide(cls, question_num: int, question: str,
                              bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Question number circle
        draw.ellipse([cls.WIDTH//2 - 80, 80, cls.WIDTH//2 + 80, 240], fill=cls.ACCENT)
        num_font = cls.get_font(70, bold=True)
        draw.text((cls.WIDTH//2 - 25, 115), str(question_num), fill=(0, 0, 0), font=num_font)
        
        # Question box
        draw.rounded_rectangle([100, 350, cls.WIDTH - 100, 750], 
                               radius=30, fill=(20, 20, 20))
        
        question_font = cls.get_font(55)
        cls._draw_wrapped_text(draw, question, question_font, 
                               cls.TEXT_PRIMARY, 150, 420, cls.WIDTH - 300)
        
        # Thinking dots
        think_font = cls.get_font(60)
        draw.text((cls.WIDTH//2 - 50, 850), "🤔", font=think_font)
        
        return img
    
    @classmethod
    def create_answer_slide(cls, question_num: int, question: str, answer: str,
                            bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        # Small question at top
        q_font = cls.get_font(35)
        cls._draw_wrapped_text(draw, f"Q{question_num}: {question}", q_font, 
                               cls.TEXT_SECONDARY, 100, 80, cls.WIDTH - 200)
        
        # Big answer reveal
        draw.rounded_rectangle([80, 350, cls.WIDTH - 80, 850], 
                               radius=40, fill=cls.ACCENT)
        
        label_font = cls.get_font(50, bold=True)
        draw.text((150, 380), "✨ ANSWER ✨", fill=(0, 0, 0), font=label_font)
        
        answer_font = cls.get_font(60, bold=True)
        cls._draw_wrapped_text(draw, answer, answer_font, 
                               (0, 0, 0), 150, 500, cls.WIDTH - 300)
        
        return img
    
    @classmethod
    def create_subscribe_slide(cls, message: str,
                               bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        title_font = cls.get_font(75, bold=True)
        draw.text((cls.WIDTH//2 - 380, 200), "🔔 DON'T FORGET! 🔔", 
                  fill=cls.ACCENT, font=title_font)
        
        draw.rounded_rectangle([150, 400, cls.WIDTH - 150, 800], 
                               radius=30, fill=(30, 30, 30))
        
        msg_font = cls.get_font(45)
        cls._draw_wrapped_text(draw, message, msg_font, 
                               cls.TEXT_PRIMARY, 200, 480, cls.WIDTH - 400)
        
        return img
    
    @classmethod
    def create_outro_slide(cls, message: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:  # CHANGED
        img = cls._make_canvas(bg_image)  # CHANGED
        draw = ImageDraw.Draw(img)
        
        title_font = cls.get_font(100, bold=True)
        draw.text((cls.WIDTH//2 - 280, 250), "BYE! 👋", fill=cls.ACCENT, font=title_font)
        
        msg_font = cls.get_font(50)
        cls._draw_wrapped_text(draw, message, msg_font, 
                               cls.TEXT_PRIMARY, 200, 500, cls.WIDTH - 400)
        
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
