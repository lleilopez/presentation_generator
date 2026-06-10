"""
Run this script once to generate the two placeholder .pptx template files.
  python create_templates.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

TEMPLATES_DIR = Path(__file__).parent / "templates"


def _rgb(hex_color: str) -> RGBColor:
    h = hex_color.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _apply_background(slide, hex_color: str) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = _rgb(hex_color)


def _style_title(slide, hex_color: str, size_pt: int = 36) -> None:
    if not slide.shapes.title:
        return
    for para in slide.shapes.title.text_frame.paragraphs:
        for run in para.runs:
            run.font.color.rgb = _rgb(hex_color)
            run.font.bold = True
            run.font.size = Pt(size_pt)


def _style_body(slide, hex_color: str, size_pt: int = 20) -> None:
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 1:
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    run.font.color.rgb = _rgb(hex_color)
                    run.font.size = Pt(size_pt)


def create_corporate_blue() -> None:
    """Deep navy background, white title, light-blue body text."""
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    layout = prs.slide_layouts[1]  # Title and Content
    slide = prs.slides.add_slide(layout)

    _apply_background(slide, "#1A2E4A")

    if slide.shapes.title:
        slide.shapes.title.text = "Template Placeholder"
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 1:
            shape.text = "Content goes here"

    _style_title(slide, "#FFFFFF")
    _style_body(slide, "#A8C8FF")

    TEMPLATES_DIR.mkdir(exist_ok=True)
    prs.save(TEMPLATES_DIR / "corporate_blue.pptx")
    print("  created: corporate_blue.pptx")


def create_fresh_light() -> None:
    """Off-white background, forest-green title, dark body text."""
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(layout)

    _apply_background(slide, "#F8F9FA")

    if slide.shapes.title:
        slide.shapes.title.text = "Template Placeholder"
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 1:
            shape.text = "Content goes here"

    _style_title(slide, "#2D6A4F")
    _style_body(slide, "#1B1B1B")

    prs.save(TEMPLATES_DIR / "fresh_light.pptx")
    print("  created: fresh_light.pptx")


if __name__ == "__main__":
    print("Creating templates...")
    create_corporate_blue()
    create_fresh_light()
    print("Done.")
