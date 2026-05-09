<script setup>
import { computed, nextTick, onMounted, ref } from "vue";
import {
  Bot,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  FileDown,
  FileText,
  Grid2X2,
  Hammer,
  Loader2,
  LogIn,
  Mic,
  MoreHorizontal,
  Paperclip,
  PanelLeftClose,
  Plus,
  RefreshCw,
  RotateCcw,
  Search,
  Send,
  Settings,
  X,
} from "lucide-vue-next";

const initialSource = `\\documentclass[11pt]{article}
\\usepackage[margin=1in]{geometry}

% Core packages
\\usepackage{amsmath,amssymb}
\\usepackage{tikz-cd}
\\usepackage{multicol}

% Paragraphs
\\setlength{\\parindent}{0pt}
\\setlength{\\parskip}{1\\baselineskip}

\\title{Untitled}
\\author{Author Name}
\\date{\\today}

\\begin{document}
\\maketitle

\\section{Introduction}

\\end{document}
`;

const source = ref(initialSource);
const instruction = ref("");
const engine = ref("latexmk");
const health = ref(null);
const busyCompile = ref(false);
const busyCodex = ref(false);
const log = ref("");
const pdfUrl = ref("");
const codexAnswer = ref("");
const editorTextarea = ref(null);
const lineScrollTop = ref(0);

const sourceLines = computed(() => source.value.split("\n").length);
const sourceChars = computed(() => source.value.length);
const lineNumbers = computed(() => Array.from({ length: sourceLines.value }, (_, index) => index + 1));
const canCompile = computed(() => source.value.trim().length > 0 && !busyCompile.value);
const hasTools = computed(() => Boolean(health.value?.codex_available && health.value?.latex_engines?.length));
const assistantPlaceholder = "Ask anything";

async function loadHealth() {
  try {
    const response = await fetch("/api/health");
    health.value = await response.json();
    if (health.value.latex_engines?.length && !health.value.latex_engines.includes(engine.value)) {
      engine.value = health.value.latex_engines[0];
    }
  } catch {
    health.value = { ok: false, codex_available: false, latex_engines: [] };
  }
}

function revokePdfUrl() {
  if (pdfUrl.value) {
    URL.revokeObjectURL(pdfUrl.value);
    pdfUrl.value = "";
  }
}

function pdfBase64ToUrl(pdfBase64) {
  const binary = atob(pdfBase64);
  const bytes = new Uint8Array(binary.length);
  for (let index = 0; index < binary.length; index += 1) {
    bytes[index] = binary.charCodeAt(index);
  }
  return URL.createObjectURL(new Blob([bytes], { type: "application/pdf" }));
}

async function compile() {
  busyCompile.value = true;
  log.value = "Compiling...";
  revokePdfUrl();

  try {
    const response = await fetch("/api/latex/compile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source: source.value, engine: engine.value }),
    });
    const result = await response.json();
    log.value = result.log || "No compiler output.";
    if (result.ok && result.pdf_base64) {
      pdfUrl.value = pdfBase64ToUrl(result.pdf_base64);
    }
  } catch (error) {
    log.value = `Request failed: ${error.message}`;
  } finally {
    busyCompile.value = false;
  }
}

async function askCodex() {
  if (!instruction.value.trim()) {
    return;
  }

  busyCodex.value = true;
  codexAnswer.value = "Codex is reading the document...";

  try {
    const response = await fetch("/api/codex/assist", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source: source.value, instruction: instruction.value }),
    });
    const result = await response.json();
    codexAnswer.value = result.answer || result.stderr || "Codex returned no content.";
  } catch (error) {
    codexAnswer.value = `Request failed: ${error.message}`;
  } finally {
    busyCodex.value = false;
  }
}

function downloadTex() {
  const url = URL.createObjectURL(new Blob([source.value], { type: "text/plain;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "main.tex";
  link.click();
  URL.revokeObjectURL(url);
}

async function resetDocument() {
  source.value = initialSource;
  log.value = "";
  codexAnswer.value = "";
  revokePdfUrl();
  await nextTick();
  syncLineScroll();
}

function syncLineScroll() {
  lineScrollTop.value = editorTextarea.value?.scrollTop || 0;
}

onMounted(async () => {
  await loadHealth();
  await nextTick();
  syncLineScroll();
  if (health.value?.latex_engines?.length) {
    compile();
  }
});
</script>

<template>
  <main class="semantic-style-new prism-shell">
    <aside class="left-rail" aria-label="Project sidebar">
      <div class="rail-top">
        <Settings :size="18" />
        <PanelLeftClose :size="16" />
      </div>

      <div class="project-title">
        <span>New Project</span>
        <ChevronDown :size="15" />
      </div>

      <div class="sidebar-tabs" role="tablist" aria-label="Project views">
        <button class="sidebar-tab active" type="button">Files</button>
        <button class="sidebar-tab" type="button">Chats</button>
        <div class="sidebar-actions">
          <Search :size="15" />
          <Plus :size="15" />
        </div>
      </div>

      <section class="signin-card" aria-label="Access notice">
        <div class="notice-row">
          <strong>Don't lose access</strong>
          <span>i</span>
        </div>
        <p>You are not logged in. Sign in to not lose your projects as well as edit and preview them from other devices.</p>
        <button class="signin-button" type="button">Sign In or Sign Up</button>
      </section>

      <button class="file-item active" type="button">
        <FileText :size="14" />
        <span>main.tex</span>
      </button>

      <div class="sidebar-spacer"></div>

      <section class="outline" aria-label="Document outline">
        <div class="outline-title">
          <ChevronDown :size="13" />
          <span>Outline</span>
        </div>
        <button class="outline-item" type="button">Introduction</button>
      </section>

      <div class="signin-footer">
        <LogIn :size="15" />
        <span>Sign in</span>
        <ChevronDown :size="13" />
        <button type="button">Duplicate</button>
      </div>
    </aside>

    <section class="editor-column" aria-label="LaTeX editor">
      <header class="editor-topbar">
        <button class="round-icon" type="button" title="New file">
          <Plus :size="14" />
        </button>
        <button class="tab-chip active" type="button">
          <FileText :size="13" />
          <span>main.tex</span>
        </button>
        <div class="editor-tools">
          <select v-model="engine" aria-label="Compiler engine">
            <option value="latexmk">latexmk</option>
            <option value="xelatex">xelatex</option>
            <option value="pdflatex">pdflatex</option>
          </select>
          <button class="tools-pill" type="button" title="Tools">
            <span>Tools</span>
            <Grid2X2 :size="15" />
          </button>
        </div>
      </header>

      <div class="code-wrap">
        <div class="line-gutter" :style="{ transform: `translateY(${-lineScrollTop}px)` }" aria-hidden="true">
          <span v-for="line in lineNumbers" :key="line">{{ line }}</span>
        </div>
        <textarea
          ref="editorTextarea"
          v-model="source"
          class="latex-editor"
          spellcheck="false"
          aria-label="LaTeX source"
          @scroll="syncLineScroll"
        ></textarea>
      </div>

      <section class="assistant-dock" aria-label="Codex assistant">
        <button v-if="codexAnswer" class="assistant-close" type="button" title="Hide answer" @click="codexAnswer = ''">
          <X :size="16" />
        </button>
        <div class="assistant-copy">
          <strong>{{ codexAnswer ? "Codex response" : "Welcome to Prism!" }}</strong>
          <p v-if="!codexAnswer">
            Prism helps you write and refine LaTeX, and supports your research with explanations, proofs, citations, and summaries.
          </p>
          <pre v-else>{{ codexAnswer }}</pre>
        </div>
        <form class="assistant-form" @submit.prevent="askCodex">
          <input v-model="instruction" :placeholder="assistantPlaceholder" aria-label="Codex prompt" />
          <button type="button" title="Attach context">
            <Paperclip :size="17" />
          </button>
          <button type="button" title="Voice mode">
            <Mic :size="17" />
          </button>
          <button type="submit" :disabled="busyCodex || !instruction.trim()" title="Ask Codex">
            <Loader2 v-if="busyCodex" :size="17" class="spin" />
            <Send v-else :size="17" />
          </button>
        </form>
      </section>
    </section>

    <section class="preview-column" aria-label="PDF preview">
      <header class="preview-toolbar">
        <button class="compile-button" type="button" :disabled="!canCompile" @click="compile">
          <Loader2 v-if="busyCompile" :size="17" class="spin" />
          <RefreshCw v-else :size="17" />
          <span>Compile</span>
        </button>

        <div class="preview-actions">
          <span class="page-count">01 <em>of 01</em></span>
          <button type="button">Zoom to fit <ChevronDown :size="14" /></button>
          <button type="button" title="Export PDF" @click="downloadTex">
            <FileDown :size="16" />
          </button>
          <button type="button" title="More options">
            <MoreHorizontal :size="17" />
          </button>
        </div>
      </header>

      <div class="pdf-stage">
        <iframe v-if="pdfUrl" :src="pdfUrl" title="Compiled PDF preview"></iframe>
        <div v-else class="paper-placeholder">
          <div class="paper-title">Untitled</div>
          <div class="paper-author">Author Name</div>
          <div class="paper-date">May 9, 2026</div>
          <div class="paper-section"><strong>1</strong><span>Introduction</span></div>
          <div class="paper-page">1</div>
        </div>
      </div>

      <footer class="preview-history" aria-label="Preview navigation">
        <button type="button" title="Undo">
          <RotateCcw :size="15" />
        </button>
        <button type="button" title="Redo">
          <RefreshCw :size="15" />
        </button>
        <button type="button" title="Previous">
          <ChevronLeft :size="16" />
        </button>
        <button type="button" title="Next">
          <ChevronRight :size="16" />
        </button>
      </footer>

      <aside class="floating-health" :class="{ ready: hasTools }" aria-label="Local tool status">
        <Bot :size="15" />
        <span>{{ hasTools ? "Local tools ready" : "Checking tools" }}</span>
        <Hammer :size="15" />
      </aside>
    </section>
  </main>
</template>
