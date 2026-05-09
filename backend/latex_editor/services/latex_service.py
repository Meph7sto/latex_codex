from __future__ import annotations

import base64
import shutil
import subprocess
import uuid
from pathlib import Path


ENGINE_COMMANDS = {
    "latexmk": ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
    "xelatex": ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
    "pdflatex": ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
}


def runtime_temp_root() -> Path:
    temp_root = Path(__file__).resolve().parents[2] / ".runtime" / "tmp"
    temp_root.mkdir(parents=True, exist_ok=True)
    return temp_root


def make_workspace(prefix: str) -> Path:
    workspace = runtime_temp_root() / f"{prefix}-{uuid.uuid4().hex}"
    workspace.mkdir(parents=True, exist_ok=False)
    return workspace


def available_engines() -> list[str]:
    return [engine for engine in ENGINE_COMMANDS if shutil.which(engine)]


def compile_latex(source: str, engine: str = "latexmk", timeout: int = 45) -> dict[str, str | bool | None]:
    if engine not in ENGINE_COMMANDS:
        raise ValueError(f"Unsupported LaTeX engine: {engine}")
    if not shutil.which(engine):
        return {
            "ok": False,
            "engine": engine,
            "log": f"LaTeX engine '{engine}' was not found on PATH.",
            "pdf_base64": None,
        }

    workdir = make_workspace("codex-latex")
    try:
        tex_path = workdir / "main.tex"
        pdf_path = workdir / "main.pdf"
        tex_path.write_text(source, encoding="utf-8")

        try:
            completed = subprocess.run(
                ENGINE_COMMANDS[engine],
                cwd=workdir,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            return {
                "ok": False,
                "engine": engine,
                "log": f"Compilation timed out after {timeout} seconds.\n{exc.stdout or ''}\n{exc.stderr or ''}",
                "pdf_base64": None,
            }

        output = "\n".join(part for part in [completed.stdout, completed.stderr] if part)
        if completed.returncode != 0 or not pdf_path.exists():
            return {
                "ok": False,
                "engine": engine,
                "log": output or "Compilation failed without output.",
                "pdf_base64": None,
            }

        return {
            "ok": True,
            "engine": engine,
            "log": output,
            "pdf_base64": base64.b64encode(pdf_path.read_bytes()).decode("ascii"),
        }
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
