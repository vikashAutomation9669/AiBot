"""Generate AI Chatbot architecture PowerPoint presentation."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

OUTPUT = Path(__file__).parent.parent / "docs" / "AI_Chatbot_Architecture.pptx"

# Brand colors
PRIMARY = RGBColor(0x1A, 0x56, 0xDB)      # Blue
SECONDARY = RGBColor(0x0F, 0x17, 0x2A)    # Dark navy
ACCENT = RGBColor(0x06, 0xB6, 0xD4)       # Cyan
LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)     # Slate 100
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x64, 0x74, 0x8B)
GREEN = RGBColor(0x10, 0xB9, 0x81)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)


def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title_bar(slide, title: str, subtitle: str = "") -> None:
    bar = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.1)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = PRIMARY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(9), Inches(0.7))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.5), Inches(0.75), Inches(9), Inches(0.35))
        sp = sb.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(13)
        sp.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)


def add_bullet_slide(prs, title: str, bullets: list[str], subtitle: str = "") -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, title, subtitle)

    box = slide.shapes.add_textbox(Inches(0.6), Inches(1.4), Inches(8.8), Inches(5.5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.size = Pt(16)
        p.font.color.rgb = SECONDARY
        p.space_after = Pt(10)


def add_box(slide, left, top, width, height, text, fill_color, font_size=11, bold=False):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    shape.line.width = Pt(1)

    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = WHITE if fill_color != LIGHT_BG else SECONDARY
    p.alignment = PP_ALIGN.CENTER
    return shape


def add_arrow(slide, x1, y1, x2, y2):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    conn.line.color.rgb = GRAY
    conn.line.width = Pt(1.5)
    return conn


def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # ── Slide 1: Title ──────────────────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, SECONDARY)

    accent_bar = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(3.2), Inches(10), Inches(0.08)
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = ACCENT
    accent_bar.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(8.4), Inches(1.2))
    tp = title_box.text_frame.paragraphs[0]
    tp.text = "AI Chatbot"
    tp.font.size = Pt(44)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.9), Inches(8.4), Inches(0.6))
    sp = sub_box.text_frame.paragraphs[0]
    sp.text = "Production-Ready Architecture Overview"
    sp.font.size = Pt(22)
    sp.font.color.rgb = ACCENT

    meta = slide.shapes.add_textbox(Inches(0.8), Inches(3.6), Inches(8.4), Inches(1.5))
    mf = meta.text_frame
    for i, line in enumerate([
        "FastAPI · LangChain · LangGraph · ChromaDB · PostgreSQL · Streamlit",
        "Clean Architecture · RAG · Tool Calling · Streaming · Docker",
    ]):
        p = mf.paragraphs[0] if i == 0 else mf.add_paragraph()
        p.text = line
        p.font.size = Pt(14)
        p.font.color.rgb = GRAY
        p.space_after = Pt(6)

    # ── Slide 2: Overview ───────────────────────────────────────────
    add_bullet_slide(
        prs,
        "Project Overview",
        [
            "Production-ready conversational AI with retrieval-augmented generation (RAG)",
            "LangGraph ReAct agent with calculator and web search tools",
            "Real-time streaming responses via Server-Sent Events (SSE)",
            "Conversation memory persisted in PostgreSQL",
            "PDF document upload → chunk → embed → ChromaDB vector search",
            "Swappable LLM provider (OpenAI default, extensible interface)",
            "Structured logging, .env configuration, Docker Compose deployment",
            "13 unit tests with pytest — full clean architecture separation",
        ],
        subtitle="Key capabilities at a glance",
    )

    # ── Slide 3: Tech Stack ─────────────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "Technology Stack", "Layered, production-grade tooling")

    stacks = [
        ("Backend", PRIMARY, ["Python 3.12", "FastAPI", "Uvicorn", "Pydantic"]),
        ("AI / ML", PURPLE, ["LangChain", "LangGraph", "OpenAI SDK", "Tiktoken"]),
        ("Data", GREEN, ["PostgreSQL", "SQLAlchemy (async)", "ChromaDB", "PyPDF"]),
        ("Frontend", ORANGE, ["Streamlit", "HTTPX", "SSE Client"]),
        ("DevOps", ACCENT, ["Docker", "Docker Compose", "structlog", "pytest"]),
    ]
    for i, (label, color, items) in enumerate(stacks):
        col = i % 3
        row = i // 3
        x = Inches(0.5 + col * 3.15)
        y = Inches(1.5 + row * 2.8)
        add_box(slide, x, y, Inches(2.9), Inches(0.45), label, color, font_size=14, bold=True)
        box = slide.shapes.add_textbox(x, y + Inches(0.55), Inches(2.9), Inches(1.8))
        tf = box.text_frame
        tf.word_wrap = True
        for j, item in enumerate(items):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            p.text = f"•  {item}"
            p.font.size = Pt(13)
            p.font.color.rgb = SECONDARY
            p.space_after = Pt(4)

    # ── Slide 4: High-Level Architecture ────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "High-Level System Architecture", "End-to-end component view")

    # Top: Streamlit
    add_box(slide, Inches(3.5), Inches(1.4), Inches(3), Inches(0.65),
            "Streamlit Frontend\n(Port 8501)", ORANGE, 12, True)
    # API
    add_box(slide, Inches(3.5), Inches(2.5), Inches(3), Inches(0.65),
            "FastAPI  api/\n(Port 8000)", PRIMARY, 12, True)
    add_arrow(slide, Inches(5), Inches(2.05), Inches(5), Inches(2.5))

    # Services row
    svc_y = Inches(3.5)
    add_box(slide, Inches(0.5), svc_y, Inches(2.5), Inches(0.7),
            "ChatService\nservices/", PRIMARY, 11, True)
    add_box(slide, Inches(3.5), svc_y, Inches(2.5), Inches(0.7),
            "LangGraph Agent\nagents/", PURPLE, 11, True)
    add_box(slide, Inches(6.5), svc_y, Inches(2.5), Inches(0.7),
            "VectorRetriever\nrag/", GREEN, 11, True)
    add_arrow(slide, Inches(5), Inches(3.15), Inches(5), Inches(3.5))

    # Bottom row
    bot_y = Inches(4.8)
    add_box(slide, Inches(0.5), bot_y, Inches(2.2), Inches(0.65),
            "Memory\nPostgreSQL", GREEN, 11, True)
    add_box(slide, Inches(3.0), bot_y, Inches(2.2), Inches(0.65),
            "Tools\ncalc · search", PURPLE, 11, True)
    add_box(slide, Inches(5.5), bot_y, Inches(2.2), Inches(0.65),
            "ChromaDB\nVector Store", GREEN, 11, True)
    add_box(slide, Inches(8.0), bot_y, Inches(1.5), Inches(0.65),
            "OpenAI\nLLM", ACCENT, 11, True)

    for x in [Inches(1.75), Inches(4.75), Inches(7.75)]:
        add_arrow(slide, x, Inches(4.2), x, Inches(4.8))

    note = slide.shapes.add_textbox(Inches(0.5), Inches(5.8), Inches(9), Inches(0.8))
    np = note.text_frame.paragraphs[0]
    np.text = "HTTP/SSE  →  Service Layer  →  Agent + RAG + Memory  →  External LLM & Data Stores"
    np.font.size = Pt(12)
    np.font.italic = True
    np.font.color.rgb = GRAY
    np.alignment = PP_ALIGN.CENTER

    # ── Slide 5: Clean Architecture Layers ──────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "Clean Architecture Layers", "Dependency rule: outer layers depend on inner abstractions")

    layers = [
        ("Presentation Layer", ORANGE, "frontend/streamlit_app.py  ·  api/routes/  ·  api/schemas/"),
        ("Application Layer", PRIMARY, "services/chat_service.py  ·  services/document_service.py  ·  app/dependencies.py"),
        ("Domain / AI Layer", PURPLE, "agents/  ·  memory/  ·  rag/  ·  tools/  ·  prompts/  ·  models/"),
        ("Infrastructure Layer", GREEN, "database/  ·  services/llm/  ·  ChromaDB  ·  PostgreSQL  ·  OpenAI SDK"),
        ("Cross-Cutting", ACCENT, "app/config.py  ·  app/logging.py  ·  .env  ·  Docker"),
    ]
    for i, (name, color, desc) in enumerate(layers):
        y = Inches(1.35 + i * 1.05)
        add_box(slide, Inches(0.5), y, Inches(2.2), Inches(0.75), name, color, 12, True)
        desc_box = slide.shapes.add_textbox(Inches(2.9), y + Inches(0.1), Inches(6.6), Inches(0.65))
        dp = desc_box.text_frame.paragraphs[0]
        dp.text = desc
        dp.font.size = Pt(12)
        dp.font.color.rgb = SECONDARY

    # ── Slide 6: Chat Request Flow ──────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "Chat Request Flow", "From user message to streamed response")

    steps = [
        ("1", "User sends message\nvia Streamlit or API"),
        ("2", "ChatService loads\nconversation history"),
        ("3", "RAG: similarity search\nin ChromaDB (optional)"),
        ("4", "LangGraph agent invokes\nLLM with context + tools"),
        ("5", "Tool loop if needed\n(calc / web search)"),
        ("6", "Response streamed via SSE\nand saved to PostgreSQL"),
    ]
    for i, (num, text) in enumerate(steps):
        col = i % 3
        row = i // 3
        x = Inches(0.5 + col * 3.15)
        y = Inches(1.5 + row * 2.5)
        circle = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.OVAL, x, y, Inches(0.45), Inches(0.45)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = PRIMARY
        circle.line.fill.background()
        cp = circle.text_frame.paragraphs[0]
        cp.text = num
        cp.font.size = Pt(14)
        cp.font.bold = True
        cp.font.color.rgb = WHITE
        cp.alignment = PP_ALIGN.CENTER

        add_box(slide, x + Inches(0.55), y, Inches(2.35), Inches(0.85), text, LIGHT_BG, 11)

        if col < 2 and row == 0:
            add_arrow(slide, x + Inches(2.95), y + Inches(0.42), x + Inches(3.15), y + Inches(0.42))
        if i == 2:
            add_arrow(slide, x + Inches(1.4), y + Inches(0.9), x + Inches(1.4), y + Inches(1.1))

    # ── Slide 7: RAG Pipeline ───────────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "RAG Pipeline", "Retrieval-Augmented Generation workflow")

    rag_steps = [
        ("PDF Upload", "POST /api/v1/documents/upload", ORANGE),
        ("Extract Text", "rag/loader.py — PyPDF", PRIMARY),
        ("Chunk Text", "rag/chunker.py — 1000 tokens, 200 overlap", PRIMARY),
        ("Embed & Store", "OpenAI Embeddings → ChromaDB", GREEN),
        ("Query", "Similarity search top-K chunks", GREEN),
        ("Inject Context", "Prompt template → LangGraph agent", PURPLE),
    ]
    for i, (title, desc, color) in enumerate(rag_steps):
        y = Inches(1.4 + i * 0.85)
        add_box(slide, Inches(0.5), y, Inches(2.0), Inches(0.65), title, color, 12, True)
        db = slide.shapes.add_textbox(Inches(2.7), y + Inches(0.12), Inches(6.8), Inches(0.5))
        dp = db.text_frame.paragraphs[0]
        dp.text = desc
        dp.font.size = Pt(13)
        dp.font.color.rgb = SECONDARY
        if i < len(rag_steps) - 1:
            add_arrow(slide, Inches(1.5), y + Inches(0.68), Inches(1.5), y + Inches(0.82))

    # ── Slide 8: Module Map ───────────────────────────────────────────
    add_bullet_slide(
        prs,
        "Module Structure",
        [
            "app/        — Config, structured logging, FastAPI factory, DI container",
            "api/        — REST routes (chat, documents, health) + Pydantic schemas",
            "services/   — ChatService, DocumentService, LLM provider factory",
            "agents/     — LangGraph ReAct graph with tool-calling loop",
            "memory/     — ConversationMemoryService (PostgreSQL persistence)",
            "rag/        — PDF loader, text chunker, ChromaDB VectorRetriever",
            "tools/      — Safe calculator (AST) + DuckDuckGo web search",
            "database/   — Async SQLAlchemy ORM, connection pool, repository pattern",
            "models/     — Domain Pydantic entities (Conversation, Message)",
            "frontend/   — Streamlit chat UI with streaming and PDF upload",
            "tests/      — pytest suite (13 tests: API, RAG, tools, memory, config)",
        ],
        subtitle="12 modules — single responsibility per package",
    )

    # ── Slide 9: LangGraph Agent ────────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "LangGraph Agent Design", "ReAct pattern with conditional tool routing")

    add_box(slide, Inches(3.5), Inches(1.5), Inches(3), Inches(0.7),
            "START\nUser Message + RAG Context", LIGHT_BG, 11, True)
    add_box(slide, Inches(3.5), Inches(2.6), Inches(3), Inches(0.7),
            "Agent Node\nLLM + System Prompt", PURPLE, 12, True)
    add_box(slide, Inches(1.0), Inches(3.8), Inches(2.5), Inches(0.7),
            "Tool Node\ncalculator · web_search", ORANGE, 11, True)
    add_box(slide, Inches(6.5), Inches(3.8), Inches(2.5), Inches(0.7),
            "END\nFinal Response", GREEN, 12, True)

    add_arrow(slide, Inches(5), Inches(2.2), Inches(5), Inches(2.6))
    add_arrow(slide, Inches(4.2), Inches(3.3), Inches(2.2), Inches(3.8))
    add_arrow(slide, Inches(5.8), Inches(3.3), Inches(7.5), Inches(3.8))
    add_arrow(slide, Inches(2.2), Inches(3.8), Inches(4.2), Inches(3.3))

    lbl = slide.shapes.add_textbox(Inches(3.2), Inches(3.35), Inches(1.5), Inches(0.3))
    lp = lbl.text_frame.paragraphs[0]
    lp.text = "tool calls?"
    lp.font.size = Pt(10)
    lp.font.color.rgb = GRAY

    lbl2 = slide.shapes.add_textbox(Inches(6.0), Inches(3.35), Inches(1.2), Inches(0.3))
    l2 = lbl2.text_frame.paragraphs[0]
    l2.text = "no tools"
    l2.font.size = Pt(10)
    l2.font.color.rgb = GRAY

    info = slide.shapes.add_textbox(Inches(0.5), Inches(5.0), Inches(9), Inches(1.5))
    inf = info.text_frame
    for i, line in enumerate([
        "State: { messages: [...], rag_context: str }",
        "Tools execute → results appended → agent re-invoked until final answer",
        "Streaming: direct token stream when no tools; full agent loop when tools needed",
    ]):
        p = inf.paragraphs[0] if i == 0 else inf.add_paragraph()
        p.text = f"•  {line}"
        p.font.size = Pt(13)
        p.font.color.rgb = SECONDARY
        p.space_after = Pt(6)

    # ── Slide 10: API Endpoints ───────────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "API Endpoints", "REST + SSE streaming")

    endpoints = [
        ("GET  /health", "Liveness probe", GREEN),
        ("POST /api/v1/chat", "Chat — JSON or SSE stream", PRIMARY),
        ("GET  /api/v1/chat/conversations", "List user conversations", PRIMARY),
        ("POST /api/v1/documents/upload", "Upload PDF for RAG indexing", ORANGE),
        ("GET  /api/v1/documents/stats", "ChromaDB index statistics", ORANGE),
    ]
    for i, (endpoint, desc, color) in enumerate(endpoints):
        y = Inches(1.45 + i * 0.95)
        add_box(slide, Inches(0.5), y, Inches(3.8), Inches(0.65), endpoint, color, 11, True)
        db = slide.shapes.add_textbox(Inches(4.5), y + Inches(0.15), Inches(5), Inches(0.45))
        dp = db.text_frame.paragraphs[0]
        dp.text = desc
        dp.font.size = Pt(14)
        dp.font.color.rgb = SECONDARY

    # ── Slide 11: Docker Deployment ─────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "Docker Deployment", "docker compose up --build")

    add_box(slide, Inches(1.0), Inches(2.0), Inches(2.2), Inches(1.0),
            "postgres:16\nPort 5432\nConversations DB", GREEN, 11, True)
    add_box(slide, Inches(3.9), Inches(2.0), Inches(2.2), Inches(1.0),
            "api (FastAPI)\nPort 8000\nPython 3.12", PRIMARY, 11, True)
    add_box(slide, Inches(6.8), Inches(2.0), Inches(2.2), Inches(1.0),
            "frontend\n(Streamlit)\nPort 8501", ORANGE, 11, True)

    add_arrow(slide, Inches(3.2), Inches(2.5), Inches(3.9), Inches(2.5))
    add_arrow(slide, Inches(6.1), Inches(2.5), Inches(6.8), Inches(2.5))

    vol = slide.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(9), Inches(2.5))
    vf = vol.text_frame
    for i, line in enumerate([
        "Volumes: postgres_data (PostgreSQL) · chroma_data (vector embeddings)",
        "Environment: .env file — OPENAI_API_KEY, DATABASE_URL, CHROMA_PERSIST_DIR",
        "Health check: postgres pg_isready → api starts after DB ready",
        "Quick start:  cp .env.example .env  →  docker compose up --build",
    ]):
        p = vf.paragraphs[0] if i == 0 else vf.add_paragraph()
        p.text = f"•  {line}"
        p.font.size = Pt(14)
        p.font.color.rgb = SECONDARY
        p.space_after = Pt(8)

    # ── Slide 12: LLM Provider Abstraction ──────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_title_bar(slide, "Swappable LLM Provider", "Open/closed principle — extend without modifying core")

    add_box(slide, Inches(3.5), Inches(1.6), Inches(3), Inches(0.7),
            "LLMProvider (ABC)\nget_chat_model() · get_embeddings()\nstream_completion()",
            PURPLE, 11, True)
    add_box(slide, Inches(1.0), Inches(3.0), Inches(2.5), Inches(0.65),
            "OpenAIProvider\n(default)", ACCENT, 11, True)
    add_box(slide, Inches(4.0), Inches(3.0), Inches(2.5), Inches(0.65),
            "AnthropicProvider\n(future)", LIGHT_BG, 11)
    add_box(slide, Inches(7.0), Inches(3.0), Inches(2.0), Inches(0.65),
            "CustomProvider\n(future)", LIGHT_BG, 11)

    for x in [Inches(2.25), Inches(5.25), Inches(8.0)]:
        add_arrow(slide, x, Inches(2.95), Inches(5), Inches(2.3))

    add_box(slide, Inches(3.5), Inches(4.2), Inches(3), Inches(0.6),
            "LLMProviderFactory\nLLM_PROVIDER env var", PRIMARY, 12, True)
    add_arrow(slide, Inches(5), Inches(3.65), Inches(5), Inches(4.2))

    # ── Slide 13: Summary ───────────────────────────────────────────
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, SECONDARY)

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(8.4), Inches(1.0))
    tp = tb.text_frame.paragraphs[0]
    tp.text = "Summary"
    tp.font.size = Pt(36)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    points = slide.shapes.add_textbox(Inches(1.2), Inches(3.0), Inches(7.6), Inches(3.0))
    pf = points.text_frame
    for i, line in enumerate([
        "Clean architecture with 12 focused modules and dependency injection",
        "LangGraph ReAct agent with RAG, tools, and SSE streaming",
        "PostgreSQL memory + ChromaDB vector search + swappable LLM",
        "Fully containerized with Docker Compose — ready for production",
    ]):
        p = pf.paragraphs[0] if i == 0 else pf.add_paragraph()
        p.text = f"✓  {line}"
        p.font.size = Pt(16)
        p.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)
        p.space_after = Pt(12)

    thanks = slide.shapes.add_textbox(Inches(0.8), Inches(6.0), Inches(8.4), Inches(0.6))
    thp = thanks.text_frame.paragraphs[0]
    thp.text = "Questions?"
    thp.font.size = Pt(24)
    thp.font.color.rgb = ACCENT

    return prs


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs = build_presentation()
    prs.save(str(OUTPUT))
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
