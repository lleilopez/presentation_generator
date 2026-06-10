import os
import uuid
import tempfile
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

import generator

import logging
logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="PPT Generator API")

@app.on_event("startup")
async def startup_check():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if key:
        logger.info(f"ANTHROPIC_API_KEY loaded — length {len(key)}, starts with {key[:12]}...")
    else:
        logger.error("ANTHROPIC_API_KEY is NOT set — requests will fail with 401")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMPLATES_DIR = Path(__file__).parent / "templates"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "ppt_generator_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


@app.get("/api/templates")
async def get_templates():
    templates = []
    for f in sorted(TEMPLATES_DIR.glob("*.pptx")):
        templates.append({
            "name": f.stem,
            "filename": f.name,
            "label": f.stem.replace("_", " ").title(),
        })
    return templates


@app.post("/api/generate")
async def generate(
    text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    template: str = Form(...),
):
    if not text and not file:
        raise HTTPException(status_code=400, detail="Provide either text or a .docx file.")

    template_path = TEMPLATES_DIR / f"{template}.pptx"
    if not template_path.exists():
        raise HTTPException(status_code=404, detail=f"Template '{template}' not found.")

    try:
        if file:
            content = await file.read()
            input_text = generator.extract_text_from_docx(content)
            if not input_text.strip():
                raise HTTPException(status_code=400, detail="Could not extract text from the uploaded file.")
        else:
            input_text = text.strip()
            if not input_text:
                raise HTTPException(status_code=400, detail="Text input is empty.")

        slide_data = await generator.analyze_with_claude(input_text)
        output_path = OUTPUT_DIR / f"{uuid.uuid4()}.pptx"
        generator.build_pptx(slide_data, str(template_path), str(output_path))

        return FileResponse(
            path=str(output_path),
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            filename="presentation.pptx",
            background=None,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
