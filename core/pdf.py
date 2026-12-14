"""Markdown -> PDF (replaces html2pdf.js). Used for the resume and cover letters."""
import re
from pathlib import Path

import markdown as md
from fpdf import FPDF
from fpdf.fonts import FontFace

FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

# Emoji are not in the font, so swap the ones the app uses for plain labels
EMOJI_LABELS = {"📧": "Email:", "📱": "Phone:", "💼": "", "🐦": ""}
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")


def _clean(markdown_text: str) -> str:
    for emoji, label in EMOJI_LABELS.items():
        markdown_text = markdown_text.replace(emoji, label)
    markdown_text = EMOJI_RE.sub("", markdown_text)
    # <div align="center"> blocks -> plain centered paragraphs
    markdown_text = re.sub(r"</?div[^>]*>", "", markdown_text)
    return markdown_text


def markdown_to_pdf(markdown_text: str, title: str = "Document") -> bytes:
    html = md.markdown(_clean(markdown_text or ""), extensions=["extra", "sane_lists"])

    pdf = FPDF(format="A4")
    pdf.set_title(title)
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)

    font = "Helvetica"
    if (FONT_DIR / "DejaVuSans.ttf").exists():
        pdf.add_font("DejaVu", "", str(FONT_DIR / "DejaVuSans.ttf"))
        pdf.add_font("DejaVu", "B", str(FONT_DIR / "DejaVuSans-Bold.ttf"))
        pdf.add_font("DejaVu", "I", str(FONT_DIR / "DejaVuSans-Oblique.ttf"))
        pdf.add_font("DejaVu", "BI", str(FONT_DIR / "DejaVuSans-BoldOblique.ttf"))
        font = "DejaVu"
    else:  # fallback: core font only supports Latin-1
        html = html.encode("latin-1", "replace").decode("latin-1")

    # Centre the name (first H1) and the contact line under it
    html = re.sub(
        r"^\s*<h1>(.*?)</h1>\s*<p>",
        r'<h1 align="center">\1</h1>\n<p align="center">',
        html,
        count=1,
        flags=re.S,
    )

    dark, accent = "#111827", "#0f766e"
    tag_styles = {
        "h1": FontFace(family=font, emphasis="BOLD", size_pt=20, color=dark),
        "h2": FontFace(family=font, emphasis="BOLD", size_pt=14, color=accent),
        "h3": FontFace(family=font, emphasis="BOLD", size_pt=11.5, color=dark),
        "h4": FontFace(family=font, emphasis="BOLD", size_pt=10.5, color=dark),
        "a": FontFace(color="#1d4ed8"),
    }

    pdf.add_page()
    pdf.set_font(font, size=10.5)
    pdf.write_html(html, font_family=font, tag_styles=tag_styles)
    return bytes(pdf.output())
