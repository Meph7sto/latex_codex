from pydantic import BaseModel, Field


class CompileRequest(BaseModel):
    source: str = Field(min_length=1)
    engine: str = Field(default="latexmk", pattern="^(latexmk|xelatex|pdflatex)$")


class CompileResponse(BaseModel):
    ok: bool
    engine: str
    log: str
    pdf_base64: str | None = None


class CodexAssistRequest(BaseModel):
    source: str = Field(min_length=1)
    instruction: str = Field(min_length=1, max_length=4000)


class CodexAssistResponse(BaseModel):
    ok: bool
    answer: str
    stderr: str = ""


class HealthResponse(BaseModel):
    ok: bool
    codex_available: bool
    latex_engines: list[str]
