import { useState, useEffect, useRef } from 'react'

const TEMPLATE_COLORS = {
  corporate_blue: { from: '#1A2E4A', to: '#2563EB' },
  fresh_light: { from: '#D1FAE5', to: '#F8F9FA', border: '#2D6A4F' },
  default: { from: '#7C3AED', to: '#EC4899' },
}

function TemplateCard({ template, selected, onClick }) {
  const colors = TEMPLATE_COLORS[template.name] || TEMPLATE_COLORS.default
  const style = {
    background: `linear-gradient(135deg, ${colors.from} 0%, ${colors.to} 100%)`,
    ...(colors.border ? { borderBottom: `4px solid ${colors.border}` } : {}),
  }

  return (
    <div
      className={`template-card${selected ? ' selected' : ''}`}
      onClick={onClick}
      role="radio"
      aria-checked={selected}
      tabIndex={0}
      onKeyDown={e => e.key === 'Enter' && onClick()}
    >
      <div className="template-preview" style={style} />
      <span className="template-label">{template.label}</span>
      {selected && <div className="template-check">✓</div>}
    </div>
  )
}

export default function App() {
  const [inputMode, setInputMode] = useState('text')
  const [text, setText] = useState('')
  const [file, setFile] = useState(null)
  const [dragging, setDragging] = useState(false)
  const [templates, setTemplates] = useState([])
  const [selectedTemplate, setSelectedTemplate] = useState('')
  const [loading, setLoading] = useState(false)
  const [downloadUrl, setDownloadUrl] = useState(null)
  const [error, setError] = useState(null)
  const fileInputRef = useRef(null)

  useEffect(() => {
    fetch('/api/templates')
      .then(res => res.json())
      .then(data => {
        setTemplates(data)
        if (data.length > 0) setSelectedTemplate(data[0].name)
      })
      .catch(() => setError('Could not load templates. Is the backend running?'))
  }, [])

  const handleFileDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped && dropped.name.endsWith('.docx')) {
      setFile(dropped)
    } else {
      setError('Only .docx files are supported.')
    }
  }

  const handleGenerate = async () => {
    setError(null)
    setDownloadUrl(null)

    if (!selectedTemplate) {
      setError('Please select a template.')
      return
    }
    if (inputMode === 'text' && !text.trim()) {
      setError('Please paste some text to generate a presentation.')
      return
    }
    if (inputMode === 'file' && !file) {
      setError('Please upload a .docx file.')
      return
    }

    setLoading(true)

    const formData = new FormData()
    formData.append('template', selectedTemplate)
    if (inputMode === 'file') {
      formData.append('file', file)
    } else {
      formData.append('text', text)
    }

    try {
      const res = await fetch('/api/generate', { method: 'POST', body: formData })

      if (!res.ok) {
        const body = await res.json().catch(() => ({ detail: 'Unknown error' }))
        throw new Error(body.detail || 'Generation failed')
      }

      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      setDownloadUrl(url)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div className="logo">▶</div>
          <div>
            <h1>PPT Generator</h1>
            <p>Turn notes and documents into polished presentations with AI</p>
          </div>
        </div>
      </header>

      <main className="app-main">
        {/* ── Input ── */}
        <section className="card">
          <h2 className="section-title">1. Add Your Content</h2>

          <div className="tab-bar" role="tablist">
            <button
              role="tab"
              aria-selected={inputMode === 'text'}
              className={inputMode === 'text' ? 'tab active' : 'tab'}
              onClick={() => setInputMode('text')}
            >
              Paste Text
            </button>
            <button
              role="tab"
              aria-selected={inputMode === 'file'}
              className={inputMode === 'file' ? 'tab active' : 'tab'}
              onClick={() => setInputMode('file')}
            >
              Upload .docx
            </button>
          </div>

          {inputMode === 'text' ? (
            <textarea
              className="text-input"
              value={text}
              onChange={e => setText(e.target.value)}
              placeholder="Paste your notes, bullet points, meeting summaries, or any content here. Claude will structure it into slides automatically."
              rows={10}
            />
          ) : (
            <div
              className={`drop-zone${dragging ? ' dragging' : ''}${file ? ' has-file' : ''}`}
              onClick={() => fileInputRef.current?.click()}
              onDragOver={e => { e.preventDefault(); setDragging(true) }}
              onDragLeave={() => setDragging(false)}
              onDrop={handleFileDrop}
            >
              {file ? (
                <div className="file-info">
                  <span className="file-icon">📄</span>
                  <span className="file-name">{file.name}</span>
                  <button
                    className="file-remove"
                    onClick={e => { e.stopPropagation(); setFile(null) }}
                  >
                    ×
                  </button>
                </div>
              ) : (
                <>
                  <span className="drop-icon">⬆</span>
                  <p className="drop-main">Drop your .docx file here</p>
                  <p className="drop-sub">or click to browse</p>
                </>
              )}
              <input
                ref={fileInputRef}
                type="file"
                accept=".docx"
                hidden
                onChange={e => {
                  const f = e.target.files[0]
                  if (f) setFile(f)
                  e.target.value = ''
                }}
              />
            </div>
          )}
        </section>

        {/* ── Templates ── */}
        <section className="card">
          <h2 className="section-title">2. Choose a Template</h2>
          {templates.length === 0 ? (
            <p className="muted">Loading templates…</p>
          ) : (
            <div className="template-grid" role="radiogroup">
              {templates.map(t => (
                <TemplateCard
                  key={t.name}
                  template={t}
                  selected={selectedTemplate === t.name}
                  onClick={() => setSelectedTemplate(t.name)}
                />
              ))}
            </div>
          )}
        </section>

        {/* ── Generate ── */}
        <section className="card actions-card">
          <h2 className="section-title">3. Generate</h2>

          {error && (
            <div className="alert alert-error" role="alert">
              <span>⚠</span> {error}
            </div>
          )}

          {downloadUrl && (
            <div className="alert alert-success" role="alert">
              <span>✓</span> Your presentation is ready!
            </div>
          )}

          <div className="actions-row">
            <button
              className={`btn btn-primary${loading ? ' loading' : ''}`}
              onClick={handleGenerate}
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="spinner" /> Generating…
                </>
              ) : (
                'Generate Presentation'
              )}
            </button>

            {downloadUrl && (
              <a
                href={downloadUrl}
                download="presentation.pptx"
                className="btn btn-success"
              >
                ⬇ Download .pptx
              </a>
            )}
          </div>

          {loading && (
            <p className="loading-note">
              Claude is analyzing your content and building slides. This takes about 10–20 seconds.
            </p>
          )}
        </section>
      </main>
    </div>
  )
}
