# Local Codex LaTeX Editor

FastAPI + Vue application for editing LaTeX locally, compiling with the installed TeX toolchain, and asking the local Codex CLI for focused LaTeX assistance.

## Structure

- `style.css` - root style reference and shared design tokens used by the Vue app.
- `backend/` - FastAPI API for health checks, LaTeX compilation, and Codex CLI assistance.
- `frontend/` - Vue 3 + Vite editor interface.

## Run

Backend:

```powershell
cd backend
uvicorn latex_editor.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Notes

- The compile endpoint uses `latexmk`, `xelatex`, or `pdflatex` when available.
- The Codex endpoint calls `codex exec --skip-git-repo-check` in an isolated temporary workspace and returns the final response.
- The app is designed for local use. Do not expose it to the public internet without adding authentication and stricter sandboxing.
