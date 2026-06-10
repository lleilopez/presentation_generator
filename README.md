# PPT Generator

Upload a Word document or paste text, and Claude AI turns it into a polished PowerPoint presentation.

## Quick Start

### 1. Backend

```bash
cd backend

# Install dependencies (one time)
pip install -r requirements.txt

# Create the placeholder templates (one time)
python create_templates.py

# Start the API server
uvicorn main:app --reload
```

The API runs at http://localhost:8000.

### 2. Frontend

```bash
cd frontend

# Install dependencies (one time)
npm install

# Start the dev server
npm run dev
```

The UI runs at http://localhost:5173.

### 3. Environment variable

The backend expects your Anthropic API key:

```bash
# Windows PowerShell
$env:ANTHROPIC_API_KEY = "sk-ant-..."

# Windows CMD
set ANTHROPIC_API_KEY=sk-ant-...

# macOS / Linux
export ANTHROPIC_API_KEY=sk-ant-...
```

---

## Adding Templates

Drop any `.pptx` file into `backend/templates/`. The filename (without extension) becomes the template name shown in the UI. Color previews are defined in `frontend/src/App.css` under `.template-preview.<name>` — add a CSS rule there for a custom gradient.

## Project Structure

```
backend/
  main.py              FastAPI server
  generator.py         Docx parsing, Claude call, PPTX assembly
  create_templates.py  One-time template generator script
  requirements.txt
  templates/           .pptx template files

frontend/
  src/
    App.jsx            Main React component
    App.css            Styles
    main.jsx           Entry point
  index.html
  vite.config.js       Dev server + API proxy config
  package.json
```
