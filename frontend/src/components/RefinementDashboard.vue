<template>
  <div class="refinement-panel">
    <!-- Phase Header -->
    <div class="phase-header-card">
      <div class="phase-icon-wrap refinement">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="3"></circle>
          <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
        </svg>
      </div>
      <div class="phase-header-text">
        <h2 class="phase-title">Persona Refinement</h2>
        <p class="phase-desc">Analyze calibration data to compute parameter adjustments that improve simulation accuracy for each persona segment.</p>
      </div>
    </div>

    <!-- No Refinement: Generate -->
    <div v-if="!refinement && !isGenerating" class="empty-state">
      <div class="empty-icon">
        <svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5">
          <circle cx="12" cy="12" r="3"></circle>
          <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
        </svg>
      </div>
      <p class="empty-text">No refinements generated yet</p>
      <p class="empty-hint">Generate refinements to analyze calibration data and compute parameter adjustments for improved accuracy.</p>
      <button class="action-btn primary" @click="generateRefinements" :disabled="isGenerating">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <polygon points="5 3 19 12 5 21 5 3"></polygon>
        </svg>
        Generate Refinements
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
      <p class="running-text">Analyzing calibration data and computing adjustments...</p>
      <p class="running-hint">Evaluating each segment's performance to determine optimal parameter refinements.</p>
    </div>

    <!-- Refinement Results -->
    <div v-if="refinement" class="results-content">
      <!-- Summary Section -->
      <div class="summary-section">
        <div class="summary-grid">
          <!-- Total Adjustments -->
          <div class="summary-stat-card">
            <span class="summary-stat-value mono">{{ totalAdjustments }}</span>
            <span class="summary-stat-label">Total Adjustments</span>
          </div>

          <!-- Status Badge -->
          <div class="summary-stat-card">
            <span class="status-badge" :class="refinement.status || 'pending'">
              {{ refinement.status || 'pending' }}
            </span>
            <span class="summary-stat-label">Status</span>
          </div>

          <!-- Accuracy Before -->
          <div class="summary-stat-card" v-if="refinement.accuracy_before !== undefined">
            <span class="summary-stat-value mono">{{ (refinement.accuracy_before * 100).toFixed(0) }}%</span>
            <span class="summary-stat-label">Accuracy Before</span>
          </div>

          <!-- Expected Improvement -->
          <div class="summary-stat-card" v-if="refinement.expected_improvement !== undefined">
            <span class="summary-stat-value mono improvement">+{{ (refinement.expected_improvement * 100).toFixed(1) }}%</span>
            <span class="summary-stat-label">Expected Improvement</span>
          </div>
        </div>

        <!-- Summary Text -->
        <div v-if="refinement.summary" class="summary-text-block">
          <p class="summary-text">{{ refinement.summary }}</p>
        </div>

        <!-- Adjustments by Segment -->
        <div v-if="Object.keys(segmentBreakdown).length > 0" class="segment-breakdown">
          <span class="breakdown-label">Adjustments by Segment</span>
          <div class="breakdown-tags">
            <span
              v-for="(count, segment) in segmentBreakdown"
              :key="segment"
              class="breakdown-tag"
            >
              {{ segment }} <span class="tag-count mono">{{ count }}</span>
            </span>
          </div>
        </div>
      </div>

      <!-- Adjustments List -->
      <div v-if="adjustments.length > 0" class="adjustments-section">
        <h3 class="section-heading">Parameter Adjustments</h3>
        <div
          v-for="(group, entityType) in groupedAdjustments"
          :key="entityType"
          class="adjustment-group"
        >
          <div class="group-header">
            <span class="group-title">{{ entityType }}</span>
            <span class="group-count mono">{{ group.length }}</span>
          </div>
          <div class="adjustments-list">
            <div
              v-for="(adj, idx) in group"
              :key="idx"
              class="adjustment-card"
              :class="confidenceLevel(adj.confidence)"
            >
              <div class="adj-top">
                <span class="adj-param">{{ adj.parameter || adj.param_name || 'Unknown' }}</span>
                <div class="confidence-bar-wrap">
                  <div class="confidence-track">
                    <div
                      class="confidence-fill"
                      :class="confidenceLevel(adj.confidence)"
                      :style="{ width: ((adj.confidence || 0) * 100) + '%' }"
                    ></div>
                  </div>
                  <span class="confidence-value mono">{{ ((adj.confidence || 0) * 100).toFixed(0) }}%</span>
                </div>
              </div>
              <div class="adj-values">
                <span class="adj-original mono">{{ formatAdjValue(adj.original_value) }}</span>
                <svg class="adj-arrow" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="5" y1="12" x2="19" y2="12"></line>
                  <polyline points="12 5 19 12 12 19"></polyline>
                </svg>
                <span class="adj-adjusted mono">{{ formatAdjValue(adj.adjusted_value) }}</span>
              </div>
              <p v-if="adj.reason" class="adj-reason">{{ adj.reason }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <div class="phase-nav">
        <button class="nav-btn secondary" @click="generateRefinements" :disabled="isGenerating">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="23 4 23 10 17 10"></polyline>
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
          </svg>
          Re-generate Refinements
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
import { generateRefinements as apiGenerateRefinements, getRefinement } from '../api/refinement'

const props = defineProps({
  simulationId: { type: String, required: true },
  refinement: { type: Object, default: null }
})

const emit = defineEmits(['generate-refinements', 'refinements-loaded'])

const isGenerating = ref(false)
const error = ref('')

// Computed
const adjustments = computed(() => {
  return props.refinement?.adjustments || []
})

const totalAdjustments = computed(() => {
  return adjustments.value.length
})

const segmentBreakdown = computed(() => {
  const breakdown = {}
  adjustments.value.forEach(adj => {
    const segment = adj.segment || adj.entity_type || 'General'
    breakdown[segment] = (breakdown[segment] || 0) + 1
  })
  return breakdown
})

const groupedAdjustments = computed(() => {
  const groups = {}
  adjustments.value.forEach(adj => {
    const type = adj.entity_type || 'General'
    if (!groups[type]) groups[type] = []
    groups[type].push(adj)
  })
  return groups
})

// Methods
const generateRefinements = async () => {
  isGenerating.value = true
  error.value = ''
  emit('generate-refinements')

  try {
    const res = await apiGenerateRefinements({ simulation_id: props.simulationId })
    if (res.success && res.data) {
      // Fetch updated refinement data
      const refRes = await getRefinement(props.simulationId)
      const refinementData = refRes.success ? refRes.data : res.data
      emit('refinements-loaded', refinementData)
    } else {
      throw new Error(res.error || 'Refinement generation failed')
    }
  } catch (err) {
    error.value = `Refinement failed: ${err.message}`
  } finally {
    isGenerating.value = false
  }
}

const confidenceLevel = (confidence) => {
  if (confidence > 0.7) return 'conf-high'
  if (confidence >= 0.4) return 'conf-mid'
  return 'conf-low'
}

const formatAdjValue = (value) => {
  if (value === undefined || value === null) return '-'
  if (typeof value === 'number') {
    return value <= 1 && value >= 0 ? (value * 100).toFixed(1) + '%' : value.toFixed(3)
  }
  return String(value)
}
</script>

<style scoped>
.refinement-panel {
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

.phase-icon-wrap.refinement {
  background: #EDE7F6;
  color: #5E35B1;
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

/* Summary Section */
.summary-section {
  background: #FAFAFA;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 24px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.summary-stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 16px 12px;
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
}

.summary-stat-value {
  font-size: 22px;
  font-weight: 700;
  color: #000;
}

.summary-stat-value.improvement {
  color: #2E7D32;
}

.summary-stat-label {
  font-size: 10px;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 600;
}

.status-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 10px;
  text-transform: capitalize;
}

.status-badge.pending {
  background: #FFF3E0;
  color: #F57C00;
}

.status-badge.applied {
  background: #E8F5E9;
  color: #2E7D32;
}

.status-badge.superseded {
  background: #F5F5F5;
  color: #999;
}

.summary-text-block {
  margin-bottom: 20px;
}

.summary-text {
  font-size: 13px;
  color: #555;
  line-height: 1.7;
  margin: 0;
  padding: 14px 16px;
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
}

/* Segment Breakdown */
.segment-breakdown {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.breakdown-label {
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.breakdown-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.breakdown-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 500;
  color: #555;
  padding: 5px 12px;
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 10px;
}

.tag-count {
  font-size: 11px;
  font-weight: 700;
  color: #000;
  background: #F0F0F0;
  padding: 1px 6px;
  border-radius: 8px;
}

/* Adjustments Section */
.adjustments-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section-heading {
  font-size: 14px;
  font-weight: 700;
  color: #000;
  margin: 0;
}

.adjustment-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.group-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid #EAEAEA;
}

.group-title {
  font-size: 13px;
  font-weight: 700;
  color: #333;
  text-transform: capitalize;
}

.group-count {
  font-size: 11px;
  font-weight: 600;
  color: #999;
  background: #F0F0F0;
  padding: 2px 8px;
  border-radius: 8px;
}

.adjustments-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.adjustment-card {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 14px 16px;
  border-left: 3px solid #E0E0E0;
  transition: all 0.2s ease;
}

.adjustment-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.adjustment-card.conf-high {
  border-left-color: #4CAF50;
}

.adjustment-card.conf-mid {
  border-left-color: #FF9800;
}

.adjustment-card.conf-low {
  border-left-color: #BDBDBD;
}

.adj-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}

.adj-param {
  font-size: 13px;
  font-weight: 600;
  color: #000;
}

.confidence-bar-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 120px;
}

.confidence-track {
  flex: 1;
  height: 4px;
  background: #F0F0F0;
  border-radius: 2px;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.3s ease;
}

.confidence-fill.conf-high {
  background: #4CAF50;
}

.confidence-fill.conf-mid {
  background: #FF9800;
}

.confidence-fill.conf-low {
  background: #BDBDBD;
}

.confidence-value {
  font-size: 11px;
  font-weight: 600;
  color: #666;
  min-width: 30px;
  text-align: right;
}

.adj-values {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.adj-original {
  font-size: 13px;
  font-weight: 600;
  color: #999;
  text-decoration: line-through;
}

.adj-arrow {
  color: #FF6B35;
  flex-shrink: 0;
}

.adj-adjusted {
  font-size: 13px;
  font-weight: 700;
  color: #000;
}

.adj-reason {
  font-size: 12px;
  color: #666;
  line-height: 1.6;
  margin: 0;
  padding: 8px 10px;
  background: #F9F9F9;
  border-radius: 4px;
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
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .adj-top {
    flex-direction: column;
    align-items: flex-start;
  }

  .confidence-bar-wrap {
    width: 100%;
  }
}
</style>
