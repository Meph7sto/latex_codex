from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from latex_editor.schemas import (
    CodexAssistRequest,
    CodexAssistResponse,
    CompileRequest,
    CompileResponse,
    HealthResponse,
)
from latex_editor.services.codex_service import ask_codex, codex_available
from latex_editor.services.latex_service import available_engines, compile_latex

app = FastAPI(title="Local Codex LaTeX Editor", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        ok=True,
        codex_available=codex_available(),
        latex_engines=available_engines(),
    )


@app.post("/api/latex/compile", response_model=CompileResponse)
def compile_document(payload: CompileRequest) -> CompileResponse:
    result = compile_latex(payload.source, payload.engine)
    return CompileResponse(**result)


@app.post("/api/codex/assist", response_model=CodexAssistResponse)
def codex_assist(payload: CodexAssistRequest) -> CodexAssistResponse:
    result = ask_codex(payload.source, payload.instruction)
    return CodexAssistResponse(**result)
