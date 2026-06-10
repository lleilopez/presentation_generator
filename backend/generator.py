import asyncio
import io
import json
import os

import anthropic
from docx import Document
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Pt


def extract_text_from_docx(content: bytes) -> str:
    doc = Document(io.BytesIO(content))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def _call_claude_sync(text: str) -> list[dict]:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    prompt = f"""Analyze the following content and structure it into a presentation.
Return ONLY valid JSON — no explanations, no markdown fences, just the raw JSON object.

Format:
{{
  "slides": [
    {{
      "title": "Slide Title Here",
      "bullets": ["First point", "Second point", "Third point"]
    }}
  ]
}}

Rules:
- Create between 4 and 8 slides depending on the content volume
- Each slide must have 3 to 5 bullet points
- Keep slide titles concise (under 8 words)
- Keep bullet points concise and impactful (under 15 words each)
- The first slide should be a high-level overview or introduction
- The last slide should be a conclusion or key takeaways
- Cover all major topics from the content

Content to analyze:
{text}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if Claude wrapped the response
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    data = json.loads(raw)
    slides = data.get("slides", [])
    if not slides:
        raise ValueError("Claude returned an empty slide list.")
    return slides


async def analyze_with_claude(text: str) -> list[dict]:
    return await asyncio.to_thread(_call_claude_sync, text)


def build_pptx(slides: list[dict], template_path: str, output_path: str) -> None:
    prs = Presentation(template_path)
    num_template_slides = len(prs.slides)

    layouts = prs.slide_layouts
    title_layout = layouts[0]
    content_layout = layouts[1] if len(layouts) > 1 else layouts[0]

    for i, slide_info in enumerate(slides):
        layout = title_layout if i == 0 else content_layout
        slide = prs.slides.add_slide(layout)

        # Set title
        if slide.shapes.title:
            slide.shapes.title.text = slide_info.get("title", "")

        # Set body bullets
        bullets = slide_info.get("bullets", [])
        for shape in slide.placeholders:
            if shape.placeholder_format.idx == 1:
                tf = shape.text_frame
                tf.clear()
                for j, bullet_text in enumerate(bullets):
                    if j == 0:
                        para = tf.paragraphs[0]
                    else:
                        para = tf.add_paragraph()
                    para.text = bullet_text
                    para.level = 0
                break

    # Remove the placeholder slides that shipped with the template
    for _ in range(num_template_slides):
        _delete_slide(prs, 0)

    prs.save(output_path)


def _delete_slide(prs: Presentation, index: int) -> None:
    """Remove a slide by index via XML manipulation."""
    slide_id_lst = prs.slides._sldIdLst
    if index >= len(slide_id_lst):
        return

    slide_id_elem = slide_id_lst[index]
    rId = slide_id_elem.get(qn("r:id"))

    prs.part.drop_rel(rId)
    slide_id_lst.remove(slide_id_elem)
