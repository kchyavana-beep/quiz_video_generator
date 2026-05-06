"""Kids Quiz Theme - Bright, playful and fun for children!"""

import math
import random
from PIL import Image, ImageDraw, ImageFont
from typing import Optional


class KidsTheme:
    name = "Kids"

    # ── Colours ────────────────────────────────────────────────────────────────
    BACKGROUND      = (255, 243, 176)   # Warm sunny yellow
    TEXT_PRIMARY    = (50,  30,  10)    # Dark chocolate brown (easy to read)
    TEXT_SECONDARY  = (80,  50,  20)    # Lighter brown
    ACCENT_ORANGE   = (255, 140,  0)    # Bright orange
    ACCENT_RED      = (220,  50,  50)   # Friendly red
    ACCENT_GREEN    = (60,  200,  80)   # Bright grass green
    ACCENT_BLUE     = (30,  140, 255)   # Sky blue
    ACCENT_PURPLE   = (160,  80, 220)   # Fun purple
    QUESTION_BOX    = (255, 255, 255)   # White box with coloured border
    ANSWER_BOX      = (200, 255, 200)   # Pale mint green
    STAR_COLOURS    = [
        (255, 220, 0),   # Gold
        (255, 160, 0),   # Orange
        (255, 100, 150), # Pink
        (100, 200, 255), # Light blue
        (180, 120, 255), # Lavender
    ]

    # ── Dimensions ─────────────────────────────────────────────────────────────
    WIDTH  = 1920
    HEIGHT = 1080

    # ── Font helper ────────────────────────────────────────────────────────────
    @classmethod
    def get_font(cls, size: int, bold: bool = False):
        candidates_bold = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "arialbd.ttf",
            "arial.ttf",
        ]
        candidates_reg = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "arial.ttf",
        ]
        for path in (candidates_bold if bold else candidates_reg):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
        return ImageFont.load_default()

    # ── Canvas helper ──────────────────────────────────────────────────────────
    @classmethod
    def _make_canvas(cls, bg_image: Optional[Image.Image]) -> Image.Image:
        """Return a fresh canvas: custom background if provided, else sunny yellow."""
        if bg_image is not None:
            return bg_image.copy().convert("RGB")
        return Image.new("RGB", (cls.WIDTH, cls.HEIGHT), cls.BACKGROUND)

    # ── Star decoration ────────────────────────────────────────────────────────
    @classmethod
    def _draw_star(cls, draw: ImageDraw.ImageDraw,
                   cx: int, cy: int, r: int, colour: tuple, points: int = 5):
        """Draw a filled n-pointed star centred at (cx, cy) with outer radius r."""
        inner_r = r * 0.42
        pts = []
        for i in range(points * 2):
            angle = math.pi / points * i - math.pi / 2
            radius = r if i % 2 == 0 else inner_r
            pts.append((cx + radius * math.cos(angle),
                         cy + radius * math.sin(angle)))
        draw.polygon(pts, fill=colour)

    @classmethod
    def _scatter_stars(cls, draw: ImageDraw.ImageDraw,
                       seed: int = 42, count: int = 22):
        """Scatter small decorative stars around the slide edges."""
        rng = random.Random(seed)
        for _ in range(count):
            # Keep stars near the edges so they don't cover content
            edge = rng.choice(["top", "bottom", "left", "right"])
            if edge == "top":
                cx, cy = rng.randint(80, cls.WIDTH - 80), rng.randint(20, 130)
            elif edge == "bottom":
                cx, cy = rng.randint(80, cls.WIDTH - 80), rng.randint(cls.HEIGHT - 130, cls.HEIGHT - 20)
            elif edge == "left":
                cx, cy = rng.randint(20, 130), rng.randint(80, cls.HEIGHT - 80)
            else:
                cx, cy = rng.randint(cls.WIDTH - 130, cls.WIDTH - 20), rng.randint(80, cls.HEIGHT - 80)

            r    = rng.randint(18, 42)
            col  = rng.choice(cls.STAR_COLOURS)
            pts  = rng.choice([5, 6])
            cls._draw_star(draw, cx, cy, r, col, pts)

    # ── Chunky rounded box ─────────────────────────────────────────────────────
    @classmethod
    def _chunky_box(cls, draw: ImageDraw.ImageDraw,
                    coords: tuple, fill: tuple, border: tuple, border_width: int = 8):
        """Thick-bordered rounded rectangle — feels tactile and friendly."""
        x1, y1, x2, y2 = coords
        # Drop shadow (offset 6px)
        draw.rounded_rectangle([x1 + 6, y1 + 6, x2 + 6, y2 + 6],
                                radius=40, fill=(180, 160, 100))
        # Main fill
        draw.rounded_rectangle(coords, radius=40, fill=fill)
        # Thick border
        draw.rounded_rectangle(coords, radius=40,
                                outline=border, width=border_width)

    # ── Wrapped text ───────────────────────────────────────────────────────────
    @classmethod
    def _draw_wrapped_text(cls, draw, text: str, font,
                           color: tuple, x: int, y: int, max_width: int):
        words = text.split()
        lines, current_line = [], []
        for word in words:
            test = " ".join(current_line + [word])
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            lines.append(" ".join(current_line))
        line_height = font.size + 18
        for i, line in enumerate(lines):
            draw.text((x, y + i * line_height), line, fill=color, font=font)

    # ── Centred text helper ────────────────────────────────────────────────────
    @classmethod
    def _centre_text(cls, draw, text: str, font, color: tuple, y: int):
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        draw.text(((cls.WIDTH - w) // 2, y), text, fill=color, font=font)

    # ══════════════════════════════════════════════════════════════════════════
    #  Slide factories
    # ══════════════════════════════════════════════════════════════════════════

    @classmethod
    def create_intro_slide(cls, title: str, intro_text: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:
        img  = cls._make_canvas(bg_image)
        draw = ImageDraw.Draw(img)

        cls._scatter_stars(draw, seed=1)

        # Rainbow stripe at top
        stripe_h = 22
        stripe_colours = [cls.ACCENT_RED, cls.ACCENT_ORANGE, (240, 220, 0),
                          cls.ACCENT_GREEN, cls.ACCENT_BLUE, cls.ACCENT_PURPLE]
        sw = cls.WIDTH // len(stripe_colours)
        for i, col in enumerate(stripe_colours):
            draw.rectangle([i * sw, 0, (i + 1) * sw, stripe_h], fill=col)

        # Big title
        title_font = cls.get_font(90, bold=True)
        cls._centre_text(draw, title, title_font, cls.ACCENT_ORANGE, 130)

        # Outline effect (shadow)
        bbox = draw.textbbox((0, 0), title, font=title_font)
        tx   = (cls.WIDTH - (bbox[2] - bbox[0])) // 2
        for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
            draw.text((tx + dx, 130 + dy), title, fill=cls.ACCENT_RED, font=title_font)
        draw.text((tx, 130), title, fill=cls.ACCENT_ORANGE, font=title_font)

        # Intro box
        cls._chunky_box(draw, [130, 320, cls.WIDTH - 130, 750],
                        fill=cls.QUESTION_BOX, border=cls.ACCENT_BLUE)

        intro_font = cls.get_font(46)
        cls._draw_wrapped_text(draw, intro_text, intro_font,
                               cls.TEXT_PRIMARY, 180, 370, cls.WIDTH - 360)

        # Bottom stripe
        for i, col in enumerate(stripe_colours):
            draw.rectangle([i * sw, cls.HEIGHT - stripe_h, (i + 1) * sw, cls.HEIGHT],
                            fill=col)

        return img

    @classmethod
    def create_question_slide(cls, question_num: int, question: str,
                              bg_image: Optional[Image.Image] = None) -> Image.Image:
        img  = cls._make_canvas(bg_image)
        draw = ImageDraw.Draw(img)

        cls._scatter_stars(draw, seed=question_num * 7)

        # Question number — big coloured badge
        badge_col = [cls.ACCENT_BLUE, cls.ACCENT_PURPLE,
                     cls.ACCENT_RED, cls.ACCENT_GREEN, cls.ACCENT_ORANGE]
        bc = badge_col[(question_num - 1) % len(badge_col)]
        # Circle badge
        draw.ellipse([60, 45, 230, 215], fill=bc)
        draw.ellipse([60, 45, 230, 215], outline=cls.QUESTION_BOX, width=5)
        num_font = cls.get_font(70, bold=True)
        nw = draw.textbbox((0, 0), str(question_num), font=num_font)
        nw = nw[2] - nw[0]
        draw.text((145 - nw // 2, 95), str(question_num),
                  fill=cls.QUESTION_BOX, font=num_font)

        label_font = cls.get_font(36, bold=True)
        lw = draw.textbbox((0, 0), "QUESTION", font=label_font)
        lw = lw[2] - lw[0]
        draw.text((145 - lw // 2, 168), "QUESTION",
                  fill=cls.QUESTION_BOX, font=label_font)

        # Big question box
        cls._chunky_box(draw, [80, 260, cls.WIDTH - 80, 760],
                        fill=cls.QUESTION_BOX, border=bc)

        q_font = cls.get_font(58, bold=True)
        cls._draw_wrapped_text(draw, question, q_font,
                               cls.TEXT_PRIMARY, 140, 310, cls.WIDTH - 280)

        # "Think about it!" prompt
        hint_font = cls.get_font(42)
        cls._centre_text(draw, "  Think about it!  ", hint_font, cls.ACCENT_ORANGE, 840)

        return img

    @classmethod
    def create_answer_slide(cls, question_num: int, question: str, answer: str,
                            bg_image: Optional[Image.Image] = None) -> Image.Image:
        img  = cls._make_canvas(bg_image)
        draw = ImageDraw.Draw(img)

        cls._scatter_stars(draw, seed=question_num * 13 + 5)

        # Small question recap
        recap_font = cls.get_font(36)
        cls._draw_wrapped_text(draw, f"Q{question_num}: {question}", recap_font,
                               cls.TEXT_SECONDARY, 100, 60, cls.WIDTH - 200)

        # Big "YAY!" / reveal ribbon
        ribbon_font = cls.get_font(62, bold=True)
        cls._centre_text(draw, "  ANSWER TIME!  ", ribbon_font, cls.ACCENT_GREEN, 175)

        # Answer box — mint green with thick green border
        cls._chunky_box(draw, [80, 310, cls.WIDTH - 80, 860],
                        fill=cls.ANSWER_BOX, border=cls.ACCENT_GREEN, border_width=10)

        tick_font = cls.get_font(55, bold=True)
        draw.text((130, 340), "✅", font=tick_font)
        cls._draw_wrapped_text(draw, answer,
                               cls.get_font(65, bold=True),
                               cls.TEXT_PRIMARY, 150, 420, cls.WIDTH - 300)

        # Confetti stars at bottom corners
        for cx, cy in [(100, 1000), (300, 1020), (cls.WIDTH - 100, 1000),
                       (cls.WIDTH - 300, 1020)]:
            cls._draw_star(draw, cx, cy, 35,
                           random.choice(cls.STAR_COLOURS), 5)

        return img

    @classmethod
    def create_subscribe_slide(cls, message: str,
                               bg_image: Optional[Image.Image] = None) -> Image.Image:
        img  = cls._make_canvas(bg_image)
        draw = ImageDraw.Draw(img)

        cls._scatter_stars(draw, seed=99, count=30)

        # Red "subscribe" banner
        draw.rounded_rectangle([100, 130, cls.WIDTH - 100, 310],
                                radius=35, fill=cls.ACCENT_RED)
        sub_font = cls.get_font(80, bold=True)
        cls._centre_text(draw, "  SUBSCRIBE!  ", sub_font, (255, 255, 255), 160)

        # Message box
        cls._chunky_box(draw, [130, 360, cls.WIDTH - 130, 800],
                        fill=cls.QUESTION_BOX, border=cls.ACCENT_ORANGE)

        msg_font = cls.get_font(48)
        cls._draw_wrapped_text(draw, message, msg_font,
                               cls.TEXT_PRIMARY, 180, 410, cls.WIDTH - 360)

        # Big thumbs-up
        emoji_font = cls.get_font(120)
        cls._centre_text(draw, "👍", emoji_font, cls.TEXT_PRIMARY, 840)

        return img

    @classmethod
    def create_outro_slide(cls, message: str,
                           bg_image: Optional[Image.Image] = None) -> Image.Image:
        img  = cls._make_canvas(bg_image)
        draw = ImageDraw.Draw(img)

        cls._scatter_stars(draw, seed=77, count=35)

        # Giant "WELL DONE!" text
        big_font = cls.get_font(100, bold=True)
        for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
            cls._centre_text(draw, "WELL DONE! 🏆", big_font, cls.ACCENT_ORANGE, 200 + dy)
        cls._centre_text(draw, "WELL DONE! 🏆", big_font, cls.ACCENT_RED, 200)

        # Thank-you box
        cls._chunky_box(draw, [130, 370, cls.WIDTH - 130, 800],
                        fill=cls.QUESTION_BOX, border=cls.ACCENT_PURPLE)

        msg_font = cls.get_font(50)
        cls._draw_wrapped_text(draw, message, msg_font,
                               cls.TEXT_PRIMARY, 180, 420, cls.WIDTH - 360)

        # Stars row at bottom
        star_y = 890
        for i, cx in enumerate(range(200, cls.WIDTH - 150, 220)):
            cls._draw_star(draw, cx, star_y, 40,
                           cls.STAR_COLOURS[i % len(cls.STAR_COLOURS)], 5)

        return img
