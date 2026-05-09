from __future__ import annotations

import shutil
import subprocess
import uuid
from pathlib import Path


def runtime_temp_root() -> Path:
    temp_root = Path(__file__).resolve().parents[2] / ".runtime" / "tmp"
    temp_root.mkdir(parents=True, exist_ok=True)
    return temp_root


def make_workspace(prefix: str) -> Path:
    workspace = runtime_temp_root() / f"{prefix}-{uuid.uuid4().hex}"
    workspace.mkdir(parents=True, exist_ok=False)
    return workspace


def codex_available() -> bool:
    return codex_command() is not None


def codex_command() -> str | None:
    for candidate in ("codex.cmd", "codex.exe", "codex"):
        path = shutil.which(candidate)
        if path:
            return path
    return None


def ask_codex(source: str, instruction: str, timeout: int = 120) -> dict[str, str | bool]:
    command = codex_command()
    if not command:
        return {"ok": False, "answer": "", "stderr": "Codex CLI was not found on PATH."}

    prompt = (
        "You are helping edit a LaTeX document. "
        "Return concise, directly usable LaTeX guidance or a replacement snippet when appropriate.\n\n"
        f"Instruction:\n{instruction}\n\n"
        f"LaTeX source:\n```latex\n{source}\n```"
    )

    workdir = make_workspace("codex-latex-assist")
    try:
        output_path = workdir / "answer.txt"
        try:
            completed = subprocess.run(
                [
                    command,
                    "exec",
                    "--skip-git-repo-check",
                    "--cd",
                    str(workdir),
                    "-o",
                    str(output_path),
                    "-",
                ],
                input=prompt,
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
                "answer": "",
                "stderr": f"Codex timed out after {timeout} seconds.\n{exc.stderr or ''}",
            }

        answer = output_path.read_text(encoding="utf-8") if output_path.exists() else completed.stdout
        return {
            "ok": completed.returncode == 0,
            "answer": answer.strip(),
            "stderr": (completed.stderr or "").strip(),
        }
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
