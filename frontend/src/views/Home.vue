<template>
  <div class="home-container">
    <!-- Ambient background glow -->
    <div class="ambient-glow" aria-hidden="true"></div>

    <!-- Top Navigation Bar -->
    <nav class="navbar" :class="{ scrolled: isScrolled }" aria-label="Main navigation">
      <div class="nav-inner">
        <div class="nav-left">
          <div class="nav-brand" role="banner">
            <span class="brand-mark" aria-hidden="true">M</span>
            <span class="brand-text">MIROFISH</span>
          </div>
          <div class="nav-menu" role="menubar">
            <a href="#how-it-works" class="nav-link" role="menuitem" @click.prevent="scrollToSection('how-it-works')">How It Works</a>
            <a href="#features" class="nav-link" role="menuitem" @click.prevent="scrollToSection('features')">Features</a>
            <a href="#launch" class="nav-link" role="menuitem" @click.prevent="scrollToSection('launch')">Launch</a>
          </div>
        </div>
        <div class="nav-right">
          <a href="https://github.com/fogu13/MiroFish2" target="_blank" rel="noopener" class="nav-link github-nav" aria-label="View project on GitHub">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>
            GitHub
          </a>
          <button class="nav-cta" @click="scrollToSection('launch')">Start Simulation</button>
        </div>
      </div>
    </nav>

    <main>
    <!-- Hero Section -->
    <section class="hero-section" aria-labelledby="hero-title">
      <div class="hero-content">
        <div class="hero-left">
          <div class="hero-badge">
            <span class="badge-dot"></span>
            <span class="badge-text">Campaign Simulation Engine</span>
            <span class="badge-version">v0.1</span>
          </div>

          <h1 id="hero-title" class="hero-title">
            Test Your Campaign on<br>
            <span class="hero-gradient">a Million Consumers</span><br>
            Before You Spend a Dollar
          </h1>

          <p class="hero-subtitle">
            MiroFish builds a synthetic audience from your market research, runs multi-agent simulations across consumer segments, and delivers prediction reports with conversion likelihood, risks, and strategic recommendations.
          </p>

          <div class="hero-actions">
            <button class="btn-primary" @click="scrollToSection('launch')">
              Launch Engine
              <span class="btn-icon">→</span>
            </button>
            <button class="btn-secondary" @click="scrollToSection('how-it-works')">
              See How It Works
            </button>
          </div>

          <div class="hero-proof">
            <span class="proof-item">Built on OASIS multi-agent framework</span>
            <span class="proof-sep">·</span>
            <span class="proof-item">Knowledge graph powered by Zep</span>
          </div>
        </div>

        <div class="hero-right">
          <!-- Animated terminal preview -->
          <div class="terminal-preview" role="img" aria-label="Animated terminal showing a sample simulation run">
            <div class="terminal-bar">
              <div class="terminal-dots">
                <span class="dot dot-red"></span>
                <span class="dot dot-yellow"></span>
                <span class="dot dot-green"></span>
              </div>
              <span class="terminal-title">mirofish — simulation</span>
            </div>
            <div class="terminal-body">
              <div v-for="(line, i) in terminalLines" :key="i" class="terminal-line" :class="{ visible: visibleLines > i }">
                <span class="line-prefix" :class="line.type">{{ line.prefix }}</span>
                <span class="line-text">{{ line.text }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- How It Works — Pipeline -->
    <section id="how-it-works" class="pipeline-section" aria-labelledby="pipeline-heading">
      <div class="section-inner">
        <div class="section-label">HOW IT WORKS</div>
        <h2 id="pipeline-heading" class="section-heading">From Research to Recommendations in Six Steps</h2>

        <div class="pipeline-grid">
          <div
            v-for="(step, i) in pipelineSteps"
            :key="i"
            class="pipeline-card"
            :class="{ active: activeStep === i }"
            @mouseenter="activeStep = i"
          >
            <div class="pipeline-num">{{ String(i + 1).padStart(2, '0') }}</div>
            <div class="pipeline-icon">{{ step.icon }}</div>
            <h3 class="pipeline-title">{{ step.title }}</h3>
            <p class="pipeline-desc">{{ step.desc }}</p>
            <div class="pipeline-tech">{{ step.tech }}</div>
          </div>
        </div>

        <!-- Connecting line -->
        <div class="pipeline-connector">
          <div class="connector-line"></div>
          <div class="connector-flow"></div>
        </div>
      </div>
    </section>

    <!-- Features — Bento Grid -->
    <section id="features" class="features-section" aria-labelledby="features-heading">
      <div class="section-inner">
        <div class="section-label">WHY MIROFISH</div>
        <h2 id="features-heading" class="section-heading">Built for Marketers Who Think in Systems</h2>

        <div class="bento-grid">
          <!-- Large card: Feedback Loop -->
          <div class="bento-card bento-wide">
            <div class="bento-header">
              <span class="bento-badge">USP</span>
              <h3>Self-Learning Feedback Loop</h3>
            </div>
            <p class="bento-desc">The only simulation engine that learns from reality. Feed back real campaign data, and MiroFish recalibrates its agents for increasingly accurate predictions.</p>
            <div class="feedback-cycle">
              <div v-for="(node, i) in feedbackNodes" :key="i" class="cycle-node" :class="{ highlight: cycleHighlight === i }">
                <span class="cycle-icon">{{ node.icon }}</span>
                <span class="cycle-label">{{ node.label }}</span>
              </div>
            </div>
          </div>

          <!-- Metric cards -->
          <div class="bento-card bento-metric">
            <div class="metric-number">$5</div>
            <div class="metric-label">Average cost per simulation run</div>
          </div>

          <div class="bento-card bento-metric">
            <div class="metric-number accent">1M+</div>
            <div class="metric-label">Consumer agents per simulation</div>
          </div>

          <!-- Medium card: Multi-platform -->
          <div class="bento-card">
            <h3>Dual-Platform Simulation</h3>
            <p class="bento-desc">Run parallel simulations on Twitter and Reddit-style platforms simultaneously. Compare how campaigns perform across different social dynamics.</p>
          </div>

          <!-- Medium card: Ethical -->
          <div class="bento-card">
            <h3>Ethical Guardrails</h3>
            <p class="bento-desc">Built-in screening for manipulative targeting, dark patterns, bias detection, and transparency scoring. Responsible marketing by default.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Launch Console -->
    <section id="launch" class="launch-section" aria-labelledby="launch-heading">
      <div class="section-inner">
        <div class="section-label">GET STARTED</div>
        <h2 id="launch-heading" class="section-heading">Launch Your First Simulation</h2>

        <div class="launch-grid">
          <!-- Console -->
          <div class="console-card">
            <!-- Upload -->
            <div class="console-block">
              <div class="console-block-header">
                <span class="block-label">01 / Market Research Data</span>
                <span class="block-meta">PDF, MD, TXT</span>
              </div>
              <div
                class="upload-zone"
                :class="{ 'drag-over': isDragOver, 'has-files': files.length > 0 }"
                role="button"
                tabindex="0"
                aria-label="Upload market research files. Drag and drop or click to browse."
                @dragover.prevent="handleDragOver"
                @dragleave.prevent="handleDragLeave"
                @drop.prevent="handleDrop"
                @click="triggerFileInput"
                @keydown.enter="triggerFileInput"
                @keydown.space.prevent="triggerFileInput"
              >
                <input
                  ref="fileInput"
                  type="file"
                  multiple
                  accept=".pdf,.md,.txt"
                  @change="handleFileSelect"
                  style="display: none"
                  :disabled="loading"
                />

                <div v-if="files.length === 0" class="upload-placeholder">
                  <div class="upload-icon-wrap">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
                  </div>
                  <div class="upload-label">Drag & drop files here</div>
                  <div class="upload-hint">or click to browse</div>
                </div>

                <div v-else class="file-list">
                  <div v-for="(file, index) in files" :key="index" class="file-item">
                    <span class="file-icon">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
                    </span>
                    <span class="file-name">{{ file.name }}</span>
                    <button @click.stop="removeFile(index)" class="remove-btn" aria-label="Remove file">&times;</button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Divider -->
            <div class="console-divider"></div>

            <!-- Prompt -->
            <div class="console-block">
              <div class="console-block-header">
                <span class="block-label">>_ 02 / Campaign Prompt</span>
              </div>
              <div class="input-wrapper">
                <textarea
                  v-model="formData.simulationRequirement"
                  class="prompt-input"
                  placeholder="Describe your marketing campaign scenario in natural language...

Example: If Brand X launches a sustainability campaign targeting Gen Z, how will different consumer segments react?"
                  rows="5"
                  :disabled="loading"
                ></textarea>
              </div>
            </div>

            <!-- Launch Button -->
            <button
              class="launch-btn"
              @click="startSimulation"
              :disabled="!canSubmit || loading"
            >
              <span v-if="!loading">Launch Engine</span>
              <span v-else>Initializing...</span>
              <span class="launch-arrow">→</span>
            </button>
          </div>

          <!-- Info sidebar -->
          <div class="launch-info">
            <div class="info-card">
              <h4>What happens next?</h4>
              <div class="info-steps">
                <div class="info-step">
                  <span class="info-step-num">1</span>
                  <span>Your documents are parsed and a knowledge graph is built</span>
                </div>
                <div class="info-step">
                  <span class="info-step-num">2</span>
                  <span>Consumer agent profiles are generated from the graph</span>
                </div>
                <div class="info-step">
                  <span class="info-step-num">3</span>
                  <span>Multi-agent simulation runs across platforms</span>
                </div>
                <div class="info-step">
                  <span class="info-step-num">4</span>
                  <span>An analysis report is generated with recommendations</span>
                </div>
                <div class="info-step">
                  <span class="info-step-num">5</span>
                  <span>You can chat with any agent or the report</span>
                </div>
              </div>
            </div>

            <div class="info-card info-card-accent">
              <h4>Requirements</h4>
              <ul class="info-list">
                <li>At least one market research document</li>
                <li>A campaign scenario description</li>
                <li>API keys configured in .env</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- History Database -->
    <section class="history-section" aria-label="Simulation history">
      <HistoryDatabase />
    </section>
    </main>

    <!-- Footer -->
    <footer class="site-footer">
      <div class="footer-inner">
        <div class="footer-left">
          <span class="footer-brand">MIROFISH</span>
          <span class="footer-copy">Campaign Simulation Engine</span>
        </div>
        <div class="footer-right">
          <a href="https://github.com/fogu13/MiroFish2" target="_blank" rel="noopener" class="footer-link">GitHub</a>
          <span class="footer-sep">·</span>
          <span class="footer-attr">Built on <a href="https://github.com/666ghj/MiroFish" target="_blank" rel="noopener">MiroFish</a> (AGPL-3.0)</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import HistoryDatabase from '../components/HistoryDatabase.vue'

const router = useRouter()

// --- Scroll state ---
const isScrolled = ref(false)
const handleScroll = () => {
  isScrolled.value = window.scrollY > 40
}

// --- Terminal animation ---
const terminalLines = [
  { prefix: '▸', text: 'Parsing market research document...', type: 'info' },
  { prefix: '✓', text: 'Extracted 47 market signals', type: 'success' },
  { prefix: '▸', text: 'Building knowledge graph...', type: 'info' },
  { prefix: '✓', text: 'Graph built: 128 nodes, 340 edges', type: 'success' },
  { prefix: '▸', text: 'Generating consumer profiles...', type: 'info' },
  { prefix: '✓', text: '12 agent personas created', type: 'success' },
  { prefix: '▸', text: 'Running dual-platform simulation...', type: 'info' },
  { prefix: '◉', text: 'Agent "Sarah_GenZ" posted: "This brand gets it!"', type: 'agent' },
  { prefix: '◉', text: 'Agent "Mike_Skeptic" replied: "Just greenwashing?"', type: 'agent' },
  { prefix: '✓', text: 'Simulation complete — 847 interactions', type: 'success' },
  { prefix: '▸', text: 'Generating analysis report...', type: 'info' },
  { prefix: '✓', text: 'Report ready: 72% positive reception', type: 'done' },
]
const visibleLines = ref(0)
let terminalTimer = null

const startTerminalAnimation = () => {
  visibleLines.value = 0
  const showNext = () => {
    if (visibleLines.value < terminalLines.length) {
      visibleLines.value++
      terminalTimer = setTimeout(showNext, 600 + Math.random() * 400)
    } else {
      terminalTimer = setTimeout(() => startTerminalAnimation(), 3000)
    }
  }
  terminalTimer = setTimeout(showNext, 800)
}

// --- Pipeline steps ---
const activeStep = ref(0)
const pipelineSteps = [
  { icon: '◇', title: 'Graph Build', desc: 'Upload market research. MiroFish extracts signals and builds a knowledge graph of your market landscape.', tech: 'Zep Cloud · GraphRAG' },
  { icon: '◈', title: 'Environment Setup', desc: 'Consumer profiles are auto-generated. Configure simulation platform, agent count, and duration.', tech: 'OASIS Framework' },
  { icon: '▶', title: 'Run Simulation', desc: 'Multi-agent simulation runs across dual platforms with dynamic memory updates and real-time tracking.', tech: 'Twitter + Reddit' },
  { icon: '◆', title: 'Analysis Report', desc: 'ReportAgent analyzes simulation data, generating insights on sentiment, risks, and segment behavior.', tech: 'LLM-Powered' },
  { icon: '◫', title: 'Deep Interaction', desc: 'Chat with any consumer agent in the simulated world. Ask the ReportAgent follow-up questions.', tech: 'Interactive Chat' },
  { icon: '↻', title: 'Feedback Loop', desc: 'Feed real campaign data back. MiroFish recalibrates agents and generates refined recommendations.', tech: 'Self-Learning' },
]

// --- Feedback cycle animation ---
const feedbackNodes = [
  { icon: '📊', label: 'Predictions' },
  { icon: '📈', label: 'Real Data' },
  { icon: '⚖️', label: 'Calibration' },
  { icon: '🔧', label: 'Refinement' },
  { icon: '🎯', label: 'Recommendations' },
]
const cycleHighlight = ref(0)
let cycleTimer = null

// --- Form state ---
const formData = ref({ simulationRequirement: '' })
const files = ref([])
const loading = ref(false)
const isDragOver = ref(false)
const fileInput = ref(null)

const canSubmit = computed(() => {
  return formData.value.simulationRequirement.trim() !== '' && files.value.length > 0
})

// File handling
const triggerFileInput = () => { if (!loading.value) fileInput.value?.click() }
const handleFileSelect = (e) => addFiles(Array.from(e.target.files))
const handleDragOver = () => { if (!loading.value) isDragOver.value = true }
const handleDragLeave = () => { isDragOver.value = false }
const handleDrop = (e) => {
  isDragOver.value = false
  if (loading.value) return
  addFiles(Array.from(e.dataTransfer.files))
}
const addFiles = (newFiles) => {
  const valid = newFiles.filter(f => ['pdf', 'md', 'txt'].includes(f.name.split('.').pop().toLowerCase()))
  files.value.push(...valid)
}
const removeFile = (i) => files.value.splice(i, 1)

// Navigation
const scrollToSection = (id) => {
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
}

const startSimulation = () => {
  if (!canSubmit.value || loading.value) return
  import('../store/pendingUpload.js').then(({ setPendingUpload }) => {
    setPendingUpload(files.value, formData.value.simulationRequirement)
    router.push({ name: 'Process', params: { projectId: 'new' } })
  })
}

// Lifecycle
onMounted(() => {
  window.addEventListener('scroll', handleScroll)
  startTerminalAnimation()
  cycleTimer = setInterval(() => {
    cycleHighlight.value = (cycleHighlight.value + 1) % feedbackNodes.length
  }, 1500)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
  clearTimeout(terminalTimer)
  clearInterval(cycleTimer)
})
</script>

<style scoped>
/* ============================================================
   LAYOUT
   ============================================================ */
.home-container {
  min-height: 100vh;
  background: var(--bg-primary);
  color: var(--text-primary);
  position: relative;
  overflow-x: hidden;
}

.ambient-glow {
  position: fixed;
  top: -200px;
  left: 50%;
  transform: translateX(-50%);
  width: 900px;
  height: 600px;
  background: radial-gradient(ellipse, var(--accent-glow), transparent 70%);
  pointer-events: none;
  z-index: 0;
}

.section-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 32px;
}

/* ============================================================
   NAVBAR
   ============================================================ */
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  height: 56px;
  background: rgba(10, 10, 12, 0.6);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid transparent;
  transition: all 0.3s ease;
}

.navbar.scrolled {
  background: rgba(10, 10, 12, 0.95);
  border-bottom-color: var(--border-subtle);
}

.nav-inner {
  max-width: 1200px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
}

.nav-left {
  display: flex;
  align-items: center;
  gap: 40px;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-mark {
  width: 28px;
  height: 28px;
  background: var(--accent);
  color: var(--bg-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-weight: 800;
  font-size: 0.85rem;
  border-radius: 6px;
}

.brand-text {
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 0.85rem;
  letter-spacing: 1.5px;
  color: var(--text-primary);
}

.nav-menu {
  display: flex;
  gap: 28px;
}

.nav-link {
  font-size: 0.85rem;
  color: var(--text-secondary);
  text-decoration: none;
  transition: color 0.2s;
  font-weight: 500;
}

.nav-link:hover {
  color: var(--text-primary);
}

.github-nav {
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.nav-cta {
  background: var(--accent);
  color: var(--bg-primary);
  border: none;
  padding: 6px 16px;
  font-size: 0.8rem;
  font-weight: 700;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.15s ease;
}

.nav-cta:hover {
  background: var(--accent-hover);
  transform: translateY(-1px);
}

/* ============================================================
   HERO
   ============================================================ */
.hero-section {
  padding: 140px 0 96px;
  position: relative;
  z-index: 1;
}

.hero-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  gap: 64px;
  align-items: center;
}

.hero-left {
  flex: 1;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  background: var(--bg-raised);
  border: 1px solid var(--border-subtle);
  border-radius: 20px;
  padding: 6px 16px;
  margin-bottom: 32px;
  font-size: 0.78rem;
}

.badge-dot {
  width: 6px;
  height: 6px;
  background: var(--success);
  border-radius: 50%;
  animation: pulse-dot 2s infinite;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.badge-text {
  color: var(--text-secondary);
  font-weight: 500;
}

.badge-version {
  color: var(--text-tertiary);
  font-family: var(--font-mono);
  font-size: 0.72rem;
}

.hero-title {
  font-family: var(--font-display);
  font-size: clamp(2.2rem, 4.5vw, 3.4rem);
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.03em;
  margin-bottom: 24px;
  color: var(--text-primary);
}

.hero-gradient {
  background: linear-gradient(90deg, var(--accent), #f0c040);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 1.05rem;
  line-height: 1.7;
  color: var(--text-secondary);
  max-width: 540px;
  margin-bottom: 36px;
}

.hero-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 32px;
}

.btn-primary {
  background: var(--accent);
  color: var(--bg-primary);
  border: none;
  padding: 12px 28px;
  font-size: 0.95rem;
  font-weight: 700;
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.15s ease;
}

.btn-primary:hover {
  background: var(--accent-hover);
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(232, 160, 32, 0.25);
}

.btn-icon {
  font-size: 1.1rem;
  transition: transform 0.15s;
}

.btn-primary:hover .btn-icon {
  transform: translateX(3px);
}

.btn-secondary {
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border-visible);
  padding: 12px 28px;
  font-size: 0.95rem;
  font-weight: 500;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.15s ease;
}

.btn-secondary:hover {
  border-color: var(--text-secondary);
  color: var(--text-primary);
}

.hero-proof {
  font-size: 0.8rem;
  color: var(--text-tertiary);
  display: flex;
  align-items: center;
  gap: 10px;
}

.proof-sep {
  color: var(--text-tertiary);
}

/* Terminal preview */
.hero-right {
  flex: 1;
  max-width: 520px;
}

.terminal-preview {
  background: var(--bg-raised);
  border: 1px solid var(--border-visible);
  border-radius: var(--radius);
  overflow: hidden;
}

.terminal-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border-subtle);
}

.terminal-dots {
  display: flex;
  gap: 6px;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.dot-red { background: #ff5f57; }
.dot-yellow { background: #febc2e; }
.dot-green { background: #28c840; }

.terminal-title {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--text-tertiary);
}

.terminal-body {
  padding: 16px;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  line-height: 1.8;
  min-height: 320px;
}

.terminal-line {
  opacity: 0;
  transform: translateY(4px);
  transition: all 0.3s ease;
}

.terminal-line.visible {
  opacity: 1;
  transform: translateY(0);
}

.line-prefix {
  margin-right: 8px;
}

.line-prefix.info { color: var(--info); }
.line-prefix.success { color: var(--success); }
.line-prefix.agent { color: var(--accent); }
.line-prefix.done { color: var(--success); font-weight: 700; }

.line-text {
  color: var(--text-secondary);
}

/* ============================================================
   PIPELINE
   ============================================================ */
.pipeline-section {
  padding: 96px 0;
  position: relative;
  z-index: 1;
}

.section-label {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.2em;
  color: var(--accent);
  margin-bottom: 12px;
  font-weight: 600;
}

.section-heading {
  font-family: var(--font-display);
  font-size: clamp(1.6rem, 3vw, 2.2rem);
  font-weight: 600;
  letter-spacing: -0.02em;
  margin-bottom: 48px;
  color: var(--text-primary);
}

.pipeline-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  position: relative;
}

.pipeline-card {
  background: var(--bg-raised);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius);
  padding: 28px 24px;
  cursor: default;
  transition: all 0.25s ease;
  position: relative;
}

.pipeline-card:hover,
.pipeline-card.active {
  border-color: var(--accent);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}

.pipeline-num {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-tertiary);
  margin-bottom: 12px;
}

.pipeline-icon {
  font-size: 1.4rem;
  margin-bottom: 12px;
  color: var(--accent);
}

.pipeline-title {
  font-size: 1.05rem;
  font-weight: 600;
  margin-bottom: 8px;
}

.pipeline-desc {
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 16px;
}

.pipeline-tech {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-tertiary);
  padding: 4px 8px;
  background: var(--bg-surface);
  border-radius: 4px;
  display: inline-block;
}

.pipeline-connector {
  display: none; /* visual connector, can be enabled via SVG later */
}

/* ============================================================
   FEATURES (BENTO)
   ============================================================ */
.features-section {
  padding: 96px 0;
  position: relative;
  z-index: 1;
}

.bento-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.bento-card {
  background: var(--bg-raised);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius);
  padding: 32px 28px;
  transition: border-color 0.3s;
}

.bento-card:hover {
  border-color: var(--border-visible);
}

.bento-card h3 {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 10px;
}

.bento-wide {
  grid-column: 1 / -1;
}

.bento-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.bento-badge {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  background: var(--accent-dim);
  color: var(--accent);
  padding: 3px 8px;
  border-radius: 4px;
}

.bento-desc {
  font-size: 0.9rem;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 20px;
}

.bento-metric {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  padding: 40px 28px;
}

.metric-number {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  margin-bottom: 8px;
}

.metric-number.accent {
  color: var(--accent);
}

.metric-label {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

/* Feedback cycle */
.feedback-cycle {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.cycle-node {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  font-size: 0.82rem;
  color: var(--text-secondary);
  transition: all 0.3s;
}

.cycle-node.highlight {
  border-color: var(--accent);
  color: var(--text-primary);
  background: var(--accent-dim);
}

.cycle-icon {
  font-size: 1rem;
}

.cycle-label {
  font-weight: 500;
}

/* ============================================================
   LAUNCH CONSOLE
   ============================================================ */
.launch-section {
  padding: 96px 0;
  position: relative;
  z-index: 1;
}

.launch-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 24px;
  align-items: start;
}

.console-card {
  background: var(--bg-raised);
  border: 1px solid var(--border-visible);
  border-radius: var(--radius);
  overflow: hidden;
}

.console-block {
  padding: 24px;
}

.console-block-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.block-label {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--text-tertiary);
  font-weight: 600;
}

.block-meta {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-tertiary);
}

.upload-zone {
  border: 1px dashed var(--border-visible);
  border-radius: var(--radius-sm);
  min-height: 140px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.25s;
  background: var(--bg-surface);
}

.upload-zone:hover {
  border-color: var(--accent);
  background: rgba(232, 160, 32, 0.03);
}

.upload-zone.drag-over {
  border-color: var(--accent);
  background: var(--accent-dim);
}

.upload-zone.has-files {
  align-items: flex-start;
}

.upload-placeholder {
  text-align: center;
  padding: 20px;
}

.upload-icon-wrap {
  width: 44px;
  height: 44px;
  border: 1px solid var(--border-visible);
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 12px;
  color: var(--text-tertiary);
}

.upload-label {
  font-size: 0.9rem;
  font-weight: 500;
  margin-bottom: 4px;
}

.upload-hint {
  font-size: 0.78rem;
  color: var(--text-tertiary);
}

.file-list {
  width: 100%;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.file-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--bg-overlay);
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 0.82rem;
}

.file-icon {
  color: var(--text-tertiary);
  display: flex;
}

.file-name {
  flex: 1;
  color: var(--text-secondary);
}

.remove-btn {
  background: none;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  font-size: 1.1rem;
  padding: 0 4px;
  transition: color 0.15s;
}

.remove-btn:hover {
  color: var(--danger);
}

.console-divider {
  height: 1px;
  background: var(--border-subtle);
  margin: 0 24px;
}

.input-wrapper {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  overflow: hidden;
  transition: border-color 0.2s;
}

.input-wrapper:focus-within {
  border-color: var(--accent);
}

.prompt-input {
  width: 100%;
  background: transparent;
  border: none;
  padding: 16px;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--text-primary);
  resize: vertical;
  outline: none;
  min-height: 120px;
}

.prompt-input::placeholder {
  color: var(--text-tertiary);
}

.launch-btn {
  width: 100%;
  background: var(--accent);
  color: var(--bg-primary);
  border: none;
  padding: 18px 24px;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 1rem;
  letter-spacing: 0.5px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.launch-btn:hover:not(:disabled) {
  background: var(--accent-hover);
}

.launch-btn:disabled {
  background: var(--bg-surface);
  color: var(--text-tertiary);
  cursor: not-allowed;
}

.launch-arrow {
  font-size: 1.2rem;
  transition: transform 0.15s;
}

.launch-btn:hover:not(:disabled) .launch-arrow {
  transform: translateX(4px);
}

/* Info sidebar */
.launch-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-card {
  background: var(--bg-raised);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius);
  padding: 24px;
}

.info-card h4 {
  font-size: 0.95rem;
  font-weight: 600;
  margin-bottom: 16px;
}

.info-card-accent {
  border-color: var(--accent-dim);
}

.info-steps {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-step {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.5;
}

.info-step-num {
  width: 22px;
  height: 22px;
  min-width: 22px;
  background: var(--bg-surface);
  border: 1px solid var(--border-visible);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--text-tertiary);
}

.info-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-list li {
  font-size: 0.85rem;
  color: var(--text-secondary);
  padding-left: 16px;
  position: relative;
}

.info-list li::before {
  content: '→';
  position: absolute;
  left: 0;
  color: var(--accent);
  font-size: 0.8rem;
}

/* ============================================================
   HISTORY
   ============================================================ */
.history-section {
  padding: 48px 0;
  position: relative;
  z-index: 1;
}

/* ============================================================
   FOOTER
   ============================================================ */
.site-footer {
  border-top: 1px solid var(--border-subtle);
  padding: 24px 0;
  position: relative;
  z-index: 1;
}

.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.footer-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.footer-brand {
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 0.8rem;
  letter-spacing: 1px;
  color: var(--text-primary);
}

.footer-copy {
  font-size: 0.78rem;
  color: var(--text-tertiary);
}

.footer-right {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.78rem;
  color: var(--text-tertiary);
}

.footer-link {
  color: var(--text-secondary);
  text-decoration: none;
  transition: color 0.15s;
}

.footer-link:hover {
  color: var(--text-primary);
}

.footer-sep {
  color: var(--text-tertiary);
}

.footer-attr a {
  color: var(--text-secondary);
  text-decoration: none;
}

.footer-attr a:hover {
  color: var(--accent);
}

/* ============================================================
   RESPONSIVE
   ============================================================ */
@media (max-width: 1024px) {
  .hero-content {
    flex-direction: column;
  }

  .hero-right {
    max-width: 100%;
  }

  .pipeline-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .launch-grid {
    grid-template-columns: 1fr;
  }

  .nav-menu {
    display: none;
  }
}

@media (max-width: 768px) {
  .pipeline-grid {
    grid-template-columns: 1fr;
  }

  .bento-grid {
    grid-template-columns: 1fr;
  }

  .hero-title {
    font-size: 2rem;
  }

  .hero-actions {
    flex-direction: column;
  }

  .footer-inner {
    flex-direction: column;
    gap: 12px;
    text-align: center;
  }
}
</style>
