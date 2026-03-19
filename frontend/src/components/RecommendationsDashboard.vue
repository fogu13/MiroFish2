<template>
  <div class="recommendations-panel">
    <!-- Phase Header -->
    <div class="phase-header-card">
      <div class="phase-icon-wrap recommendations">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
          <polyline points="22 4 12 14.01 9 11.01"></polyline>
        </svg>
      </div>
      <div class="phase-header-text">
        <h2 class="phase-title">Activation Recommendations</h2>
        <p class="phase-desc">Generate actionable activation recommendations from simulation insights, then run an ethical review to ensure responsible deployment.</p>
      </div>
    </div>

    <!-- No Recommendations: Generate -->
    <div v-if="recommendations.length === 0 && !isGenerating" class="empty-state">
      <div class="empty-icon">
        <svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
          <polyline points="22 4 12 14.01 9 11.01"></polyline>
        </svg>
      </div>
      <p class="empty-text">No recommendations generated yet</p>
      <p class="empty-hint">Generate activation recommendations based on simulation results and refinement data.</p>
      <button class="action-btn primary" @click="handleGenerateRecommendations" :disabled="isGenerating">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <polygon points="5 3 19 12 5 21 5 3"></polygon>
        </svg>
        Generate Recommendations
      </button>
    </div>

    <!-- Generating State -->
    <div v-if="isGenerating" class="running-state">
      <div class="progress-ring">
        <svg viewBox="0 0 64 64" width="64" height="64">
          <circle cx="32" cy="32" r="28" fill="none" stroke="#F0F0F0" stroke-width="4"></circle>
          <circle
            cx="32" cy="32" r="28"
            fill="none"
            stroke="#FF6B35"
            stroke-width="4"
            stroke-linecap="round"
            stroke-dasharray="176"
            stroke-dashoffset="44"
            class="progress-circle"
          ></circle>
        </svg>
      </div>
      <p class="running-text">{{ isRunningReview ? 'Running ethical review...' : 'Generating activation recommendations...' }}</p>
      <p class="running-hint">{{ isRunningReview ? 'Evaluating recommendations for bias, transparency, and consent compliance.' : 'Analyzing simulation data to produce targeted activation strategies.' }}</p>
    </div>

    <!-- Recommendations Content -->
    <div v-if="recommendations.length > 0" class="results-content">
      <!-- Recommendations Section -->
      <div class="recs-section">
        <!-- Controls -->
        <div class="recs-controls">
          <div class="filter-group">
            <span class="filter-label">Type:</span>
            <select v-model="filterType" class="filter-select">
              <option value="all">All Types</option>
              <option v-for="t in availableTypes" :key="t" :value="t">{{ t }}</option>
            </select>
          </div>
          <div class="filter-group">
            <span class="filter-label">Sort:</span>
            <select v-model="sortBy" class="filter-select">
              <option value="priority">Priority</option>
              <option value="type">Type</option>
            </select>
          </div>
          <span class="recs-count mono">{{ filteredRecommendations.length }} recommendations</span>
        </div>

        <!-- Recommendation Cards -->
        <div class="recs-grid">
          <div
            v-for="(rec, idx) in filteredRecommendations"
            :key="rec.recommendation_id || idx"
            class="rec-card"
          >
            <div class="rec-top">
              <span class="type-badge" :class="typeClass(rec.type)">{{ rec.type || 'general' }}</span>
              <span class="priority-indicator mono">
                <span v-for="s in 5" :key="s" class="priority-star" :class="{ filled: s <= (rec.priority || 0) }">*</span>
              </span>
            </div>

            <h4 class="rec-title">{{ rec.title || 'Untitled Recommendation' }}</h4>
            <p class="rec-description">{{ rec.description || '' }}</p>

            <!-- Target Segments -->
            <div v-if="rec.target_segments?.length > 0" class="rec-segments">
              <span v-for="seg in rec.target_segments" :key="seg" class="segment-tag">{{ seg }}</span>
            </div>

            <!-- Impact Estimate -->
            <div v-if="rec.impact_estimate" class="rec-impact">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline>
                <polyline points="17 6 23 6 23 12"></polyline>
              </svg>
              <span>{{ rec.impact_estimate }}</span>
            </div>

            <!-- Ethical Flags on Card -->
            <div v-if="rec.ethical_flags?.length > 0" class="rec-flags">
              <span
                v-for="(flag, fi) in rec.ethical_flags"
                :key="fi"
                class="flag-badge"
                :class="flagSeverityClass(flag.severity)"
              >
                {{ flag.type || 'flag' }}
              </span>
            </div>

            <!-- Implementation Notes (Collapsible) -->
            <div v-if="rec.implementation_notes" class="rec-impl">
              <button class="impl-toggle" @click="toggleImpl(idx)">
                <svg :class="{ rotated: expandedImpls.has(idx) }" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="6 9 12 15 18 9"></polyline>
                </svg>
                Implementation Notes
              </button>
              <div v-if="expandedImpls.has(idx)" class="impl-content">
                <p>{{ rec.implementation_notes }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Ethical Review Section -->
      <div class="ethical-section">
        <h3 class="section-heading">Ethical Review</h3>

        <!-- Run Review Button -->
        <div v-if="!ethicalReview && !isRunningReview" class="review-action">
          <button class="action-btn primary" @click="handleRunEthicalReview" :disabled="isRunningReview">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
            </svg>
            Run Ethical Review
          </button>
          <p class="review-hint">Evaluate recommendations for bias, transparency, and ethical compliance.</p>
        </div>

        <!-- Review Running -->
        <div v-if="isRunningReview" class="running-state compact">
          <div class="spinner-sm"></div>
          <span class="running-inline">Evaluating ethical compliance...</span>
        </div>

        <!-- Review Results -->
        <div v-if="ethicalReview" class="review-results">
          <!-- Overall Risk Level -->
          <div class="review-summary-grid">
            <div class="review-stat-card">
              <div class="risk-indicator" :class="riskLevelClass">
                <span class="risk-label">{{ ethicalReview.overall_risk_level || 'unknown' }}</span>
              </div>
              <span class="review-stat-label">Overall Risk</span>
            </div>

            <div class="review-stat-card">
              <div class="transparency-bar-wrap">
                <div class="transparency-track">
                  <div
                    class="transparency-fill"
                    :style="{ width: ((ethicalReview.transparency_score || 0) * 100) + '%' }"
                  ></div>
                </div>
                <span class="transparency-value mono">{{ ((ethicalReview.transparency_score || 0) * 100).toFixed(0) }}%</span>
              </div>
              <span class="review-stat-label">Transparency Score</span>
            </div>

            <div class="review-stat-card" v-if="flagsByType">
              <div class="flag-counts">
                <span v-for="(count, type) in flagsByType" :key="type" class="flag-count-item">
                  <span class="flag-count-num mono">{{ count }}</span>
                  <span class="flag-count-type">{{ type }}</span>
                </span>
              </div>
              <span class="review-stat-label">Flags by Type</span>
            </div>

            <div class="review-stat-card" v-if="flagsBySeverity">
              <div class="flag-counts">
                <span v-for="(count, sev) in flagsBySeverity" :key="sev" class="flag-count-item">
                  <span class="flag-count-num mono" :class="'sev-' + sev">{{ count }}</span>
                  <span class="flag-count-type">{{ sev }}</span>
                </span>
              </div>
              <span class="review-stat-label">Flags by Severity</span>
            </div>
          </div>

          <!-- Bias Assessment -->
          <div v-if="ethicalReview.bias_assessment" class="review-block">
            <span class="review-block-label">Bias Assessment</span>
            <p class="review-block-text">{{ ethicalReview.bias_assessment }}</p>
          </div>

          <!-- Consent Compliance -->
          <div v-if="ethicalReview.consent_compliance" class="review-block">
            <span class="review-block-label">Consent Compliance</span>
            <p class="review-block-text">{{ ethicalReview.consent_compliance }}</p>
          </div>

          <!-- Summary -->
          <div v-if="ethicalReview.summary" class="review-block">
            <span class="review-block-label">Summary</span>
            <p class="review-block-text">{{ ethicalReview.summary }}</p>
          </div>

          <!-- Expandable Flags List -->
          <div v-if="ethicalReview.flags?.length > 0" class="flags-section">
            <button class="flags-toggle" @click="showFlags = !showFlags">
              <svg :class="{ rotated: showFlags }" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="6 9 12 15 18 9"></polyline>
              </svg>
              {{ showFlags ? 'Hide' : 'Show' }} Flags ({{ ethicalReview.flags.length }})
            </button>
            <div v-if="showFlags" class="flags-list">
              <div v-for="(flag, idx) in ethicalReview.flags" :key="idx" class="flag-card">
                <div class="flag-top">
                  <span class="flag-type-badge">{{ flag.type || 'general' }}</span>
                  <span class="flag-severity-badge" :class="flagSeverityClass(flag.severity)">{{ flag.severity || 'unknown' }}</span>
                </div>
                <p class="flag-description">{{ flag.description || '' }}</p>
                <div v-if="flag.affected_segments?.length > 0" class="flag-segments">
                  <span class="flag-seg-label">Affected:</span>
                  <span v-for="seg in flag.affected_segments" :key="seg" class="segment-tag small">{{ seg }}</span>
                </div>
                <div v-if="flag.mitigation" class="flag-mitigation">
                  <span class="mitigation-label">Mitigation</span>
                  <p class="mitigation-text">{{ flag.mitigation }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <div class="phase-nav">
        <button class="nav-btn secondary" @click="handleGenerateRecommendations" :disabled="isGenerating">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="23 4 23 10 17 10"></polyline>
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
          </svg>
          Re-generate
        </button>
      </div>
    </div>

    <!-- Error Display -->
    <div v-if="error" class="error-banner">
      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="12" y1="8" x2="12" y2="12"></line>
        <line x1="12" y1="16" x2="12.01" y2="16"></line>
      </svg>
      {{ error }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import {
  generateRecommendations as apiGenerateRecommendations,
  getRecommendations,
  runEthicalReview as apiRunEthicalReview,
  getEthicalReview
} from '../api/recommendations'

const props = defineProps({
  simulationId: { type: String, required: true },
  recommendations: { type: Array, default: () => [] },
  ethicalReview: { type: Object, default: null }
})

const emit = defineEmits(['generate-recommendations', 'run-ethical-review', 'recommendations-loaded', 'ethical-review-loaded'])

const isGenerating = ref(false)
const isRunningReview = ref(false)
const error = ref('')
const filterType = ref('all')
const sortBy = ref('priority')
const expandedImpls = ref(new Set())
const showFlags = ref(false)

// Computed
const availableTypes = computed(() => {
  const types = new Set()
  props.recommendations.forEach(r => {
    if (r.type) types.add(r.type)
  })
  return Array.from(types).sort()
})

const filteredRecommendations = computed(() => {
  let recs = [...props.recommendations]

  if (filterType.value !== 'all') {
    recs = recs.filter(r => r.type === filterType.value)
  }

  if (sortBy.value === 'priority') {
    recs.sort((a, b) => (b.priority || 0) - (a.priority || 0))
  } else if (sortBy.value === 'type') {
    recs.sort((a, b) => (a.type || '').localeCompare(b.type || ''))
  }

  return recs
})

const riskLevelClass = computed(() => {
  const level = (props.ethicalReview?.overall_risk_level || '').toLowerCase()
  if (level === 'low') return 'risk-low'
  if (level === 'medium') return 'risk-medium'
  if (level === 'high') return 'risk-high'
  if (level === 'critical') return 'risk-critical'
  return 'risk-unknown'
})

const flagsByType = computed(() => {
  const flags = props.ethicalReview?.flags || []
  if (flags.length === 0) return null
  const counts = {}
  flags.forEach(f => {
    const type = f.type || 'general'
    counts[type] = (counts[type] || 0) + 1
  })
  return counts
})

const flagsBySeverity = computed(() => {
  const flags = props.ethicalReview?.flags || []
  if (flags.length === 0) return null
  const counts = {}
  flags.forEach(f => {
    const sev = f.severity || 'unknown'
    counts[sev] = (counts[sev] || 0) + 1
  })
  return counts
})

// Methods
const handleGenerateRecommendations = async () => {
  isGenerating.value = true
  error.value = ''
  emit('generate-recommendations')

  try {
    const res = await apiGenerateRecommendations({ simulation_id: props.simulationId })
    if (res.success && res.data) {
      const recsRes = await getRecommendations(props.simulationId)
      const recsData = recsRes.success ? (recsRes.data?.recommendations || recsRes.data || []) : (res.data.recommendations || res.data || [])
      emit('recommendations-loaded', recsData)
    } else {
      throw new Error(res.error || 'Recommendation generation failed')
    }
  } catch (err) {
    error.value = `Failed to generate recommendations: ${err.message}`
  } finally {
    isGenerating.value = false
  }
}

const handleRunEthicalReview = async () => {
  isRunningReview.value = true
  error.value = ''
  emit('run-ethical-review')

  try {
    const res = await apiRunEthicalReview({ simulation_id: props.simulationId })
    if (res.success && res.data) {
      const reviewRes = await getEthicalReview(props.simulationId)
      const reviewData = reviewRes.success ? reviewRes.data : res.data
      emit('ethical-review-loaded', reviewData)
    } else {
      throw new Error(res.error || 'Ethical review failed')
    }
  } catch (err) {
    error.value = `Ethical review failed: ${err.message}`
  } finally {
    isRunningReview.value = false
  }
}

const toggleImpl = (idx) => {
  const newSet = new Set(expandedImpls.value)
  if (newSet.has(idx)) {
    newSet.delete(idx)
  } else {
    newSet.add(idx)
  }
  expandedImpls.value = newSet
}

const typeClass = (type) => {
  const t = (type || '').toLowerCase()
  if (t === 'messaging') return 'type-messaging'
  if (t === 'targeting') return 'type-targeting'
  if (t === 'channel') return 'type-channel'
  if (t === 'timing') return 'type-timing'
  if (t === 'creative') return 'type-creative'
  if (t === 'budget') return 'type-budget'
  return 'type-general'
}

const flagSeverityClass = (severity) => {
  const s = (severity || '').toLowerCase()
  if (s === 'low') return 'sev-low'
  if (s === 'medium') return 'sev-medium'
  if (s === 'high') return 'sev-high'
  if (s === 'critical') return 'sev-critical'
  return 'sev-unknown'
}
</script>

<style scoped>
.recommendations-panel {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* Phase Header */
.phase-header-card {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 24px;
  background: #FAFAFA;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
}

.phase-icon-wrap {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.phase-icon-wrap.recommendations {
  background: #E0F2F1;
  color: #00695C;
}

.phase-header-text { flex: 1; }

.phase-title {
  font-size: 18px;
  font-weight: 700;
  color: #000;
  margin: 0 0 6px 0;
}

.phase-desc {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  margin: 0;
}

/* Mono utility */
.mono {
  font-family: 'JetBrains Mono', monospace;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 48px 24px;
  background: #FAFAFA;
  border: 1px dashed #DDD;
  border-radius: 8px;
}

.empty-icon {
  color: #DDD;
  margin-bottom: 16px;
}

.empty-text {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.empty-hint {
  font-size: 13px;
  color: #999;
  margin: 0 0 24px 0;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  font-size: 14px;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn.primary {
  background: #000;
  color: #FFF;
}

.action-btn.primary:hover:not(:disabled) {
  opacity: 0.8;
}

.action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Running State */
.running-state {
  text-align: center;
  padding: 48px 24px;
}

.running-state.compact {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 20px;
}

.progress-ring {
  margin: 0 auto 20px;
}

.progress-circle {
  animation: spin 1.5s linear infinite;
  transform-origin: center;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.running-text {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.running-hint {
  font-size: 13px;
  color: #999;
  margin: 0;
}

.running-inline {
  font-size: 13px;
  color: #666;
}

.spinner-sm {
  width: 16px;
  height: 16px;
  border: 2px solid #E5E5E5;
  border-top-color: #FF5722;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* Results Content */
.results-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* Recommendations Section */
.recs-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recs-controls {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 6px;
}

.filter-label {
  font-size: 11px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.filter-select {
  font-size: 12px;
  font-weight: 500;
  padding: 5px 10px;
  border: 1px solid #EAEAEA;
  border-radius: 4px;
  background: #FFF;
  color: #333;
  cursor: pointer;
  font-family: 'Space Grotesk', system-ui, sans-serif;
}

.filter-select:focus {
  outline: none;
  border-color: #000;
}

.recs-count {
  font-size: 12px;
  color: #999;
  margin-left: auto;
}

/* Recommendation Cards */
.recs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 16px;
}

.rec-card {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 16px;
  transition: all 0.2s ease;
}

.rec-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.rec-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.type-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 10px;
  text-transform: capitalize;
}

.type-messaging { background: #E3F2FD; color: #1565C0; }
.type-targeting { background: #F3E5F5; color: #7B1FA2; }
.type-channel { background: #E0F7FA; color: #00838F; }
.type-timing { background: #FFF3E0; color: #E65100; }
.type-creative { background: #FCE4EC; color: #C2185B; }
.type-budget { background: #E8F5E9; color: #2E7D32; }
.type-general { background: #F5F5F5; color: #666; }

.priority-indicator {
  display: flex;
  gap: 2px;
}

.priority-star {
  font-size: 14px;
  color: #E0E0E0;
}

.priority-star.filled {
  color: #FF6B35;
}

.rec-title {
  font-size: 14px;
  font-weight: 700;
  color: #000;
  margin: 0 0 8px 0;
  line-height: 1.4;
}

.rec-description {
  font-size: 13px;
  color: #555;
  line-height: 1.6;
  margin: 0 0 12px 0;
}

.rec-segments {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}

.segment-tag {
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  color: #666;
  background: #F0F0F0;
  padding: 2px 8px;
  border-radius: 3px;
  letter-spacing: 0.5px;
}

.segment-tag.small {
  font-size: 9px;
  padding: 1px 6px;
}

.rec-impact {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 10px;
  background: #FFF8E1;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  color: #E65100;
  margin-bottom: 10px;
}

.rec-flags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}

.flag-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 3px;
  text-transform: capitalize;
}

.flag-badge.sev-low { background: #E8F5E9; color: #2E7D32; }
.flag-badge.sev-medium { background: #FFF3E0; color: #E65100; }
.flag-badge.sev-high { background: #FFEBEE; color: #C62828; }
.flag-badge.sev-critical { background: #F44336; color: #FFF; }
.flag-badge.sev-unknown { background: #F5F5F5; color: #666; }

/* Implementation Notes */
.rec-impl {
  border-top: 1px solid #F0F0F0;
  padding-top: 8px;
}

.impl-toggle {
  display: flex;
  align-items: center;
  gap: 6px;
  background: none;
  border: none;
  padding: 4px 0;
  font-size: 11px;
  font-weight: 600;
  color: #999;
  cursor: pointer;
  font-family: 'Space Grotesk', system-ui, sans-serif;
  transition: color 0.15s;
}

.impl-toggle:hover {
  color: #333;
}

.impl-toggle svg {
  transition: transform 0.2s ease;
}

.impl-toggle svg.rotated {
  transform: rotate(180deg);
}

.impl-content {
  padding: 8px 0 0;
}

.impl-content p {
  font-size: 12px;
  color: #666;
  line-height: 1.6;
  margin: 0;
  padding: 8px 10px;
  background: #F9F9F9;
  border-radius: 4px;
}

/* Ethical Review Section */
.ethical-section {
  background: #FAFAFA;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 24px;
}

.section-heading {
  font-size: 14px;
  font-weight: 700;
  color: #000;
  margin: 0 0 16px 0;
}

.review-action {
  text-align: center;
  padding: 16px 0;
}

.review-hint {
  font-size: 12px;
  color: #999;
  margin-top: 10px;
}

/* Review Results */
.review-results {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.review-summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
}

.review-stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px 12px;
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
}

.review-stat-label {
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.risk-indicator {
  padding: 6px 16px;
  border-radius: 10px;
  font-weight: 700;
  text-transform: capitalize;
}

.risk-label {
  font-size: 13px;
}

.risk-indicator.risk-low { background: #E8F5E9; color: #2E7D32; }
.risk-indicator.risk-medium { background: #FFF3E0; color: #E65100; }
.risk-indicator.risk-high { background: #FFEBEE; color: #C62828; }
.risk-indicator.risk-critical { background: #B71C1C; color: #FFF; }
.risk-indicator.risk-unknown { background: #F5F5F5; color: #999; }

.transparency-bar-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.transparency-track {
  flex: 1;
  height: 6px;
  background: #F0F0F0;
  border-radius: 3px;
  overflow: hidden;
}

.transparency-fill {
  height: 100%;
  background: linear-gradient(90deg, #FF6B35, #4CAF50);
  border-radius: 3px;
  transition: width 0.5s ease;
}

.transparency-value {
  font-size: 14px;
  font-weight: 700;
  color: #000;
  min-width: 35px;
  text-align: right;
}

.flag-counts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

.flag-count-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.flag-count-num {
  font-size: 16px;
  font-weight: 700;
  color: #000;
}

.flag-count-num.sev-low { color: #2E7D32; }
.flag-count-num.sev-medium { color: #E65100; }
.flag-count-num.sev-high { color: #C62828; }
.flag-count-num.sev-critical { color: #B71C1C; }

.flag-count-type {
  font-size: 9px;
  color: #999;
  text-transform: capitalize;
}

/* Review Blocks */
.review-block {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
  padding: 14px 16px;
}

.review-block-label {
  display: block;
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 8px;
}

.review-block-text {
  font-size: 13px;
  color: #555;
  line-height: 1.7;
  margin: 0;
}

/* Flags Section */
.flags-section {
  border-top: 1px solid #EAEAEA;
  padding-top: 16px;
}

.flags-toggle {
  display: flex;
  align-items: center;
  gap: 6px;
  background: none;
  border: none;
  padding: 6px 0;
  font-size: 13px;
  font-weight: 600;
  color: #333;
  cursor: pointer;
  font-family: 'Space Grotesk', system-ui, sans-serif;
}

.flags-toggle svg {
  transition: transform 0.2s ease;
  color: #999;
}

.flags-toggle svg.rotated {
  transform: rotate(180deg);
}

.flags-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 12px;
}

.flag-card {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
  padding: 14px 16px;
}

.flag-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.flag-type-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 10px;
  border-radius: 10px;
  background: #F0F0F0;
  color: #555;
  text-transform: capitalize;
}

.flag-severity-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 10px;
  border-radius: 10px;
  text-transform: capitalize;
}

.flag-severity-badge.sev-low { background: #E8F5E9; color: #2E7D32; }
.flag-severity-badge.sev-medium { background: #FFF3E0; color: #E65100; }
.flag-severity-badge.sev-high { background: #FFEBEE; color: #C62828; }
.flag-severity-badge.sev-critical { background: #F44336; color: #FFF; }
.flag-severity-badge.sev-unknown { background: #F5F5F5; color: #666; }

.flag-description {
  font-size: 13px;
  color: #333;
  line-height: 1.6;
  margin: 0 0 8px 0;
}

.flag-segments {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}

.flag-seg-label {
  font-size: 10px;
  font-weight: 600;
  color: #999;
}

.flag-mitigation {
  padding: 10px 12px;
  background: #F1F8E9;
  border-radius: 4px;
}

.mitigation-label {
  display: block;
  font-size: 10px;
  font-weight: 600;
  color: #558B2F;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 4px;
}

.mitigation-text {
  font-size: 12px;
  color: #555;
  line-height: 1.6;
  margin: 0;
}

/* Phase Navigation */
.phase-nav {
  display: flex;
  justify-content: flex-start;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #EAEAEA;
}

.nav-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  font-size: 13px;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.nav-btn.secondary {
  background: #F5F5F5;
  color: #333;
}

.nav-btn.secondary:hover {
  background: #E5E5E5;
}

/* Error Banner */
.error-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #FFF;
  border: 1px solid #F44336;
  border-radius: 6px;
  color: #D32F2F;
  font-size: 13px;
}

/* Responsive */
@media (max-width: 768px) {
  .recs-grid {
    grid-template-columns: 1fr;
  }

  .review-summary-grid {
    grid-template-columns: 1fr;
  }

  .recs-controls {
    flex-direction: column;
    align-items: flex-start;
  }

  .recs-count {
    margin-left: 0;
  }
}
</style>
