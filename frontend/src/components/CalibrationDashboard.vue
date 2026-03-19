<template>
  <div class="calibration-panel">
    <!-- Phase Header -->
    <div class="phase-header-card">
      <div class="phase-icon-wrap calibration">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="18" y1="20" x2="18" y2="10"></line>
          <line x1="12" y1="20" x2="12" y2="4"></line>
          <line x1="6" y1="20" x2="6" y2="14"></line>
        </svg>
      </div>
      <div class="phase-header-text">
        <h2 class="phase-title">Calibration Results</h2>
        <p class="phase-desc">Compare simulation predictions against real-world feedback to measure accuracy, identify strengths and weaknesses, and generate improvement insights.</p>
      </div>
    </div>

    <!-- No Results: Run Calibration -->
    <div v-if="calibrationResults.length === 0 && !isRunning" class="empty-state">
      <div class="empty-icon">
        <svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5">
          <line x1="18" y1="20" x2="18" y2="10"></line>
          <line x1="12" y1="20" x2="12" y2="4"></line>
          <line x1="6" y1="20" x2="6" y2="14"></line>
        </svg>
      </div>
      <p class="empty-text">No calibration results yet</p>
      <p class="empty-hint">Run calibration to compare predictions against real feedback data and measure simulation accuracy.</p>
      <button class="action-btn primary" @click="runCalibration" :disabled="isRunning">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <polygon points="5 3 19 12 5 21 5 3"></polygon>
        </svg>
        Run Calibration
      </button>
    </div>

    <!-- Running State -->
    <div v-if="isRunning" class="running-state">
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
      <p class="running-text">Running calibration analysis...</p>
      <p class="running-hint">Comparing predictions against feedback data and computing accuracy metrics.</p>
    </div>

    <!-- Results Display -->
    <div v-if="calibrationResults.length > 0 || calibrationSummary" class="results-content">
      <!-- Summary Section -->
      <div v-if="calibrationSummary" class="summary-section">
        <div class="summary-grid">
          <!-- Overall Accuracy -->
          <div class="accuracy-card">
            <div class="accuracy-ring">
              <svg viewBox="0 0 100 100" width="100" height="100">
                <circle cx="50" cy="50" r="42" fill="none" stroke="#F0F0F0" stroke-width="6"></circle>
                <circle
                  cx="50" cy="50" r="42"
                  fill="none"
                  :stroke="accuracyColor(overallAccuracy)"
                  stroke-width="6"
                  stroke-linecap="round"
                  :stroke-dasharray="264"
                  :stroke-dashoffset="264 - (264 * overallAccuracy)"
                  transform="rotate(-90 50 50)"
                  class="accuracy-circle"
                ></circle>
              </svg>
              <div class="accuracy-center">
                <span class="accuracy-value mono">{{ (overallAccuracy * 100).toFixed(0) }}</span>
                <span class="accuracy-unit">%</span>
              </div>
            </div>
            <span class="accuracy-label">Overall Accuracy</span>
          </div>

          <!-- Key Metrics -->
          <div class="metrics-stack">
            <div class="metric-card">
              <span class="metric-label">Direction Accuracy</span>
              <span class="metric-value mono" :class="accuracyLevel(calibrationSummary.direction_accuracy || 0)">
                {{ ((calibrationSummary.direction_accuracy || 0) * 100).toFixed(0) }}%
              </span>
            </div>
            <div class="metric-card">
              <span class="metric-label">Predictions Calibrated</span>
              <span class="metric-value mono">
                {{ calibrationSummary.calibrated_count || calibrationResults.length }} / {{ calibrationSummary.total_predictions || '-' }}
              </span>
            </div>
            <div class="metric-card">
              <span class="metric-label">Average Deviation</span>
              <span class="metric-value mono">
                {{ calibrationSummary.avg_deviation !== undefined ? (calibrationSummary.avg_deviation * 100).toFixed(1) + '%' : '-' }}
              </span>
            </div>
          </div>

          <!-- Segment Performance -->
          <div class="segment-performance">
            <div v-if="strongSegments.length > 0" class="perf-group">
              <span class="perf-label">Strongest Segments</span>
              <div class="perf-tags">
                <span v-for="seg in strongSegments" :key="seg" class="perf-tag strong">{{ seg }}</span>
              </div>
            </div>
            <div v-if="weakSegments.length > 0" class="perf-group">
              <span class="perf-label">Needs Improvement</span>
              <div class="perf-tags">
                <span v-for="seg in weakSegments" :key="seg" class="perf-tag weak">{{ seg }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Key Insights -->
      <div v-if="calibrationSummary?.insights?.length > 0" class="insights-section">
        <h3 class="section-heading">Key Insights</h3>
        <div class="insights-list">
          <div v-for="(insight, idx) in calibrationSummary.insights" :key="idx" class="insight-item">
            <div class="insight-bullet">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.5V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.5A7 7 0 0 0 12 2z"></path>
              </svg>
            </div>
            <p class="insight-text">{{ insight }}</p>
          </div>
        </div>
      </div>

      <!-- Improvement Suggestions -->
      <div v-if="calibrationSummary?.suggestions?.length > 0" class="suggestions-section">
        <h3 class="section-heading">Improvement Suggestions</h3>
        <div class="suggestions-list">
          <div v-for="(suggestion, idx) in calibrationSummary.suggestions" :key="idx" class="suggestion-item">
            <span class="suggestion-num mono">{{ String(idx + 1).padStart(2, '0') }}</span>
            <p class="suggestion-text">{{ suggestion }}</p>
          </div>
        </div>
      </div>

      <!-- Detailed Results -->
      <div v-if="calibrationResults.length > 0" class="detailed-section">
        <h3 class="section-heading">Detailed Calibration Results</h3>
        <div class="results-list">
          <div
            v-for="(result, idx) in calibrationResults"
            :key="result.calibration_id || idx"
            class="result-card"
            :class="{ expanded: expandedResults.has(idx) }"
          >
            <div class="result-header" @click="toggleExpand(idx)">
              <div class="result-info">
                <span class="result-segment">{{ result.segment || 'General' }}</span>
                <span class="result-dimension">{{ result.dimension || '-' }}</span>
              </div>

              <!-- Predicted vs Actual Bars -->
              <div class="comparison-bars">
                <div class="bar-pair">
                  <span class="bar-label">Pred</span>
                  <div class="bar-track">
                    <div class="bar-fill predicted" :style="{ width: barWidth(result.predicted_value) }"></div>
                  </div>
                  <span class="bar-value mono">{{ formatValue(result.predicted_value) }}</span>
                </div>
                <div class="bar-pair">
                  <span class="bar-label">Actual</span>
                  <div class="bar-track">
                    <div class="bar-fill actual" :style="{ width: barWidth(result.actual_value) }"></div>
                  </div>
                  <span class="bar-value mono">{{ formatValue(result.actual_value) }}</span>
                </div>
              </div>

              <div class="result-score" :class="accuracyLevel(result.accuracy_score || 0)">
                <span class="score-value mono">{{ ((result.accuracy_score || 0) * 100).toFixed(0) }}%</span>
                <span class="direction-match" :class="result.direction_match ? 'match' : 'mismatch'">
                  <svg v-if="result.direction_match" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  <svg v-else viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                  </svg>
                </span>
              </div>

              <svg class="expand-icon" :class="{ rotated: expandedResults.has(idx) }" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="6 9 12 15 18 9"></polyline>
              </svg>
            </div>

            <!-- Expanded Detail -->
            <div v-if="expandedResults.has(idx)" class="result-detail">
              <div v-if="result.analysis" class="detail-block">
                <span class="detail-label">Analysis</span>
                <p class="detail-text">{{ result.analysis }}</p>
              </div>
              <div v-if="result.recommendations" class="detail-block">
                <span class="detail-label">Recommendations</span>
                <p class="detail-text">{{ result.recommendations }}</p>
              </div>
              <div class="detail-meta">
                <span v-if="result.predicted_direction" class="meta-item">
                  Predicted: <strong>{{ result.predicted_direction }}</strong>
                </span>
                <span v-if="result.actual_direction" class="meta-item">
                  Actual: <strong>{{ result.actual_direction }}</strong>
                </span>
                <span v-if="result.deviation !== undefined" class="meta-item">
                  Deviation: <strong class="mono">{{ (result.deviation * 100).toFixed(1) }}%</strong>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <div class="phase-nav">
        <button class="nav-btn secondary" @click="runCalibration" :disabled="isRunning">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="23 4 23 10 17 10"></polyline>
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
          </svg>
          Re-run Calibration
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
import { runCalibration as apiRunCalibration, getCalibrationResults, getCalibrationSummary } from '../api/calibration'

const props = defineProps({
  simulationId: { type: String, required: true },
  calibrationResults: { type: Array, default: () => [] },
  calibrationSummary: { type: Object, default: null }
})

const emit = defineEmits(['run-calibration', 'calibration-complete'])

const isRunning = ref(false)
const error = ref('')
const expandedResults = ref(new Set())

// Computed
const overallAccuracy = computed(() => {
  if (props.calibrationSummary?.overall_accuracy !== undefined) {
    return props.calibrationSummary.overall_accuracy
  }
  if (props.calibrationResults.length === 0) return 0
  const sum = props.calibrationResults.reduce((acc, r) => acc + (r.accuracy_score || 0), 0)
  return sum / props.calibrationResults.length
})

const strongSegments = computed(() => {
  return props.calibrationSummary?.strong_segments || []
})

const weakSegments = computed(() => {
  return props.calibrationSummary?.weak_segments || []
})

// Methods
const runCalibration = async () => {
  isRunning.value = true
  error.value = ''
  emit('run-calibration')

  try {
    const res = await apiRunCalibration({ simulation_id: props.simulationId })
    if (res.success && res.data) {
      // Fetch updated results and summary
      const [resultsRes, summaryRes] = await Promise.all([
        getCalibrationResults(props.simulationId),
        getCalibrationSummary(props.simulationId)
      ])

      const results = resultsRes.success ? (resultsRes.data?.results || resultsRes.data || []) : []
      const summary = summaryRes.success ? summaryRes.data : null

      emit('calibration-complete', { results, summary })
    } else {
      throw new Error(res.error || 'Calibration failed')
    }
  } catch (err) {
    error.value = `Calibration failed: ${err.message}`
  } finally {
    isRunning.value = false
  }
}

const toggleExpand = (idx) => {
  const newSet = new Set(expandedResults.value)
  if (newSet.has(idx)) {
    newSet.delete(idx)
  } else {
    newSet.add(idx)
  }
  expandedResults.value = newSet
}

const accuracyColor = (score) => {
  if (score >= 0.7) return '#4CAF50'
  if (score >= 0.4) return '#FF9800'
  return '#F44336'
}

const accuracyLevel = (score) => {
  if (score >= 0.7) return 'level-high'
  if (score >= 0.4) return 'level-mid'
  return 'level-low'
}

const barWidth = (value) => {
  if (value === undefined || value === null) return '0%'
  const clamped = Math.min(Math.max(value, 0), 1)
  return (clamped * 100) + '%'
}

const formatValue = (value) => {
  if (value === undefined || value === null) return '-'
  if (typeof value === 'number') {
    return value <= 1 && value >= 0 ? (value * 100).toFixed(0) + '%' : value.toFixed(2)
  }
  return String(value)
}
</script>

<style scoped>
.calibration-panel {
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

.phase-icon-wrap.calibration {
  background: #E8F5E9;
  color: #2E7D32;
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
  grid-template-columns: auto 1fr auto;
  gap: 24px;
  align-items: start;
}

/* Accuracy Ring */
.accuracy-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.accuracy-ring {
  position: relative;
  width: 100px;
  height: 100px;
}

.accuracy-circle {
  transition: stroke-dashoffset 1s ease-out;
}

.accuracy-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  align-items: baseline;
  gap: 1px;
}

.accuracy-value {
  font-size: 28px;
  font-weight: 700;
  color: #000;
}

.accuracy-unit {
  font-size: 14px;
  color: #999;
  font-weight: 500;
}

.accuracy-label {
  font-size: 11px;
  color: #666;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* Metrics Stack */
.metrics-stack {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.metric-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
}

.metric-label {
  font-size: 12px;
  color: #666;
}

.metric-value {
  font-size: 14px;
  font-weight: 700;
  color: #000;
}

.metric-value.level-high { color: #2E7D32; }
.metric-value.level-mid { color: #F57C00; }
.metric-value.level-low { color: #C62828; }

/* Segment Performance */
.segment-performance {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.perf-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.perf-label {
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.perf-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.perf-tag {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 10px;
}

.perf-tag.strong {
  background: #E8F5E9;
  color: #2E7D32;
}

.perf-tag.weak {
  background: #FFEBEE;
  color: #C62828;
}

/* Insights Section */
.section-heading {
  font-size: 14px;
  font-weight: 700;
  color: #000;
  margin: 0 0 16px 0;
}

.insights-section {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 20px;
}

.insights-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.insight-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.insight-bullet {
  width: 28px;
  height: 28px;
  min-width: 28px;
  background: #FFF3E0;
  color: #FF6B35;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.insight-text {
  font-size: 13px;
  color: #333;
  line-height: 1.6;
  margin: 0;
  padding-top: 4px;
}

/* Suggestions Section */
.suggestions-section {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 20px;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.suggestion-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  padding: 12px 14px;
  background: #F9F9F9;
  border-radius: 6px;
}

.suggestion-num {
  font-size: 14px;
  font-weight: 700;
  color: #E0E0E0;
  min-width: 24px;
}

.suggestion-text {
  font-size: 13px;
  color: #333;
  line-height: 1.6;
  margin: 0;
}

/* Detailed Results */
.detailed-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.result-card {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.2s ease;
}

.result-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.result-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 16px;
  cursor: pointer;
  transition: background 0.15s;
}

.result-header:hover {
  background: #FAFAFA;
}

.result-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 120px;
}

.result-segment {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}

.result-dimension {
  font-size: 11px;
  color: #999;
}

/* Comparison Bars */
.comparison-bars {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.bar-pair {
  display: flex;
  align-items: center;
  gap: 8px;
}

.bar-label {
  font-size: 9px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  min-width: 35px;
}

.bar-track {
  flex: 1;
  height: 6px;
  background: #F0F0F0;
  border-radius: 3px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.5s ease;
}

.bar-fill.predicted {
  background: #000;
}

.bar-fill.actual {
  background: #FF6B35;
}

.bar-value {
  font-size: 11px;
  font-weight: 600;
  color: #333;
  min-width: 35px;
  text-align: right;
}

/* Score */
.result-score {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 80px;
  justify-content: flex-end;
}

.score-value {
  font-size: 14px;
  font-weight: 700;
}

.result-score.level-high .score-value { color: #2E7D32; }
.result-score.level-mid .score-value { color: #F57C00; }
.result-score.level-low .score-value { color: #C62828; }

.direction-match {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.direction-match.match {
  background: #E8F5E9;
  color: #2E7D32;
}

.direction-match.mismatch {
  background: #FFEBEE;
  color: #C62828;
}

.expand-icon {
  color: #CCC;
  transition: transform 0.2s ease;
  flex-shrink: 0;
}

.expand-icon.rotated {
  transform: rotate(180deg);
}

/* Expanded Detail */
.result-detail {
  padding: 0 16px 16px;
  border-top: 1px solid #F0F0F0;
}

.detail-block {
  margin-top: 14px;
}

.detail-label {
  display: block;
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 6px;
}

.detail-text {
  font-size: 13px;
  color: #555;
  line-height: 1.7;
  margin: 0;
  padding: 10px 14px;
  background: #F9F9F9;
  border-radius: 6px;
}

.detail-meta {
  display: flex;
  gap: 16px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #F0F0F0;
  flex-wrap: wrap;
}

.meta-item {
  font-size: 12px;
  color: #666;
}

.meta-item strong {
  color: #333;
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
    grid-template-columns: 1fr;
  }

  .comparison-bars {
    display: none;
  }

  .result-header {
    flex-wrap: wrap;
  }
}
</style>
