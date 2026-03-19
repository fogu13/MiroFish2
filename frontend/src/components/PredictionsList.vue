<template>
  <div class="predictions-panel">
    <!-- Phase Header -->
    <div class="phase-header-card">
      <div class="phase-icon-wrap predictions">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.5V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.5A7 7 0 0 0 12 2z"></path>
        </svg>
      </div>
      <div class="phase-header-text">
        <h2 class="phase-title">Extracted Predictions</h2>
        <p class="phase-desc">Predictions extracted from the simulation report, representing what the model forecasted about consumer behavior and market dynamics.</p>
      </div>
    </div>

    <!-- No Predictions: Extract Action -->
    <div v-if="predictions.length === 0 && !isExtracting" class="empty-state">
      <div class="empty-icon">
        <svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.5V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.5A7 7 0 0 0 12 2z"></path>
        </svg>
      </div>
      <p class="empty-text">No predictions extracted yet</p>
      <p class="empty-hint">Extract predictions from the simulation report to begin the feedback loop process.</p>
      <button class="action-btn primary" @click="extractPredictions" :disabled="!reportId">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
        </svg>
        Extract Predictions
      </button>
      <p v-if="!reportId" class="empty-warn">No report ID available. Navigate from a completed simulation report.</p>
    </div>

    <!-- Extracting State -->
    <div v-if="isExtracting" class="extracting-state">
      <div class="extract-spinner">
        <div class="spinner-ring"></div>
        <div class="spinner-ring"></div>
        <div class="spinner-ring"></div>
      </div>
      <p class="extracting-text">Analyzing report and extracting predictions...</p>
      <p class="extracting-hint">This may take a moment as the system identifies forecasts, trends, and behavioral predictions.</p>
    </div>

    <!-- Predictions Loaded -->
    <div v-if="predictions.length > 0" class="predictions-content">
      <!-- Summary Stats -->
      <div class="summary-bar">
        <div class="summary-stat">
          <span class="summary-value mono">{{ predictions.length }}</span>
          <span class="summary-label">Total</span>
        </div>
        <div class="summary-divider"></div>
        <div class="summary-stat" v-for="(count, dim) in dimensionBreakdown" :key="dim">
          <span class="summary-value mono">{{ count }}</span>
          <span class="summary-label">{{ dim }}</span>
        </div>
        <div class="summary-divider"></div>
        <div class="summary-stat">
          <span class="summary-value mono">{{ avgConfidence }}%</span>
          <span class="summary-label">Avg Confidence</span>
        </div>
      </div>

      <!-- Predictions Grid -->
      <div class="predictions-grid">
        <div
          v-for="(pred, idx) in predictions"
          :key="pred.prediction_id || idx"
          class="prediction-card"
          :class="directionClass(pred.direction)"
        >
          <div class="card-top">
            <span class="segment-tag">{{ pred.segment || 'General' }}</span>
            <span class="dimension-badge">{{ pred.dimension || 'Unknown' }}</span>
          </div>

          <p class="claim-text">{{ pred.claim || pred.description || 'No claim text' }}</p>

          <div class="card-metrics">
            <!-- Predicted Value Bar -->
            <div class="metric-row" v-if="pred.predicted_value !== undefined">
              <span class="metric-label">Predicted</span>
              <div class="bar-track">
                <div class="bar-fill" :style="{ width: barWidth(pred.predicted_value) }"></div>
              </div>
              <span class="metric-value mono">{{ formatValue(pred.predicted_value) }}</span>
            </div>

            <!-- Direction -->
            <div class="metric-row">
              <span class="metric-label">Direction</span>
              <span class="direction-indicator" :class="directionClass(pred.direction)">
                <svg v-if="pred.direction === 'positive'" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="12" y1="19" x2="12" y2="5"></line>
                  <polyline points="5 12 12 5 19 12"></polyline>
                </svg>
                <svg v-else-if="pred.direction === 'negative'" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="12" y1="5" x2="12" y2="19"></line>
                  <polyline points="19 12 12 19 5 12"></polyline>
                </svg>
                <svg v-else-if="pred.direction === 'mixed'" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="5" y1="12" x2="19" y2="12"></line>
                  <polyline points="12 5 19 12 12 19"></polyline>
                </svg>
                <span v-else class="neutral-dash">-</span>
                {{ pred.direction || 'neutral' }}
              </span>
            </div>

            <!-- Confidence -->
            <div class="metric-row" v-if="pred.confidence !== undefined">
              <span class="metric-label">Confidence</span>
              <div class="confidence-bar">
                <div class="confidence-fill" :style="{ width: (pred.confidence * 100) + '%' }"></div>
              </div>
              <span class="metric-value mono">{{ (pred.confidence * 100).toFixed(0) }}%</span>
            </div>
          </div>
        </div>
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
import { extractPredictions as apiExtractPredictions } from '../api/predictions'

const props = defineProps({
  simulationId: { type: String, required: true },
  reportId: { type: String, default: '' },
  predictions: { type: Array, default: () => [] }
})

const emit = defineEmits(['extract', 'predictions-loaded'])

const isExtracting = ref(false)
const error = ref('')

// Computed
const dimensionBreakdown = computed(() => {
  const dims = {}
  props.predictions.forEach(p => {
    const dim = p.dimension || 'Unknown'
    dims[dim] = (dims[dim] || 0) + 1
  })
  return dims
})

const avgConfidence = computed(() => {
  if (props.predictions.length === 0) return 0
  const sum = props.predictions.reduce((acc, p) => acc + (p.confidence || 0), 0)
  return (sum / props.predictions.length * 100).toFixed(0)
})

// Methods
const extractPredictions = async () => {
  if (!props.simulationId) return
  isExtracting.value = true
  error.value = ''
  emit('extract')

  try {
    const res = await apiExtractPredictions({
      simulation_id: props.simulationId,
      report_id: props.reportId
    })
    if (res.success && res.data) {
      const preds = res.data.predictions || res.data || []
      emit('predictions-loaded', preds)
    } else {
      throw new Error(res.error || 'Extraction failed')
    }
  } catch (err) {
    error.value = `Failed to extract predictions: ${err.message}`
  } finally {
    isExtracting.value = false
  }
}

const directionClass = (direction) => {
  if (direction === 'positive') return 'dir-positive'
  if (direction === 'negative') return 'dir-negative'
  if (direction === 'mixed') return 'dir-mixed'
  return 'dir-neutral'
}

const barWidth = (value) => {
  if (value === undefined || value === null) return '0%'
  const clamped = Math.min(Math.max(value, 0), 1)
  return (clamped * 100) + '%'
}

const formatValue = (value) => {
  if (value === undefined || value === null) return '-'
  if (typeof value === 'number') {
    return value <= 1 ? (value * 100).toFixed(0) + '%' : value.toFixed(2)
  }
  return String(value)
}
</script>

<style scoped>
.predictions-panel {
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

.phase-icon-wrap.predictions {
  background: #E3F2FD;
  color: #1565C0;
}

.phase-header-text {
  flex: 1;
}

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

.empty-warn {
  font-size: 12px;
  color: #F57C00;
  margin-top: 12px;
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

/* Extracting State */
.extracting-state {
  text-align: center;
  padding: 48px 24px;
}

.extract-spinner {
  position: relative;
  width: 48px;
  height: 48px;
  margin: 0 auto 20px;
}

.spinner-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 2px solid #E5E7EB;
  border-radius: 50%;
  animation: ripple 2s cubic-bezier(0.4, 0, 0.2, 1) infinite;
}

.spinner-ring:nth-child(2) {
  animation-delay: 0.4s;
}

.spinner-ring:nth-child(3) {
  animation-delay: 0.8s;
}

@keyframes ripple {
  0% { transform: scale(0.5); opacity: 1; border-color: #FF6B35; }
  100% { transform: scale(2); opacity: 0; border-color: #FF6B35; }
}

.extracting-text {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.extracting-hint {
  font-size: 13px;
  color: #999;
  margin: 0;
}

/* Summary Bar */
.summary-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 20px;
  background: #F9F9F9;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
  flex-wrap: wrap;
}

.summary-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.summary-value {
  font-size: 16px;
  font-weight: 700;
  color: #000;
}

.summary-label {
  font-size: 9px;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.summary-divider {
  width: 1px;
  height: 28px;
  background: #E0E0E0;
}

/* Predictions Grid */
.predictions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}

.prediction-card {
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 16px;
  transition: all 0.2s ease;
  border-left: 3px solid #E0E0E0;
}

.prediction-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.prediction-card.dir-positive {
  border-left-color: #4CAF50;
}

.prediction-card.dir-negative {
  border-left-color: #F44336;
}

.prediction-card.dir-mixed {
  border-left-color: #FF6B35;
}

.prediction-card.dir-neutral {
  border-left-color: #9E9E9E;
}

.card-top {
  display: flex;
  align-items: center;
  gap: 8px;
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

.dimension-badge {
  font-size: 10px;
  font-weight: 500;
  color: #1565C0;
  background: #E3F2FD;
  padding: 2px 8px;
  border-radius: 10px;
}

.claim-text {
  font-size: 13px;
  color: #333;
  line-height: 1.6;
  margin: 0 0 14px 0;
}

.card-metrics {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-label {
  font-size: 10px;
  color: #999;
  min-width: 65px;
  flex-shrink: 0;
}

.bar-track {
  flex: 1;
  height: 4px;
  background: #F0F0F0;
  border-radius: 2px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: #000;
  border-radius: 2px;
  transition: width 0.3s ease;
}

.metric-value {
  font-size: 11px;
  font-weight: 600;
  color: #333;
  min-width: 35px;
  text-align: right;
}

.direction-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  font-weight: 600;
  text-transform: capitalize;
}

.direction-indicator.dir-positive { color: #4CAF50; }
.direction-indicator.dir-negative { color: #F44336; }
.direction-indicator.dir-mixed { color: #FF6B35; }
.direction-indicator.dir-neutral { color: #9E9E9E; }

.neutral-dash {
  font-weight: 700;
}

.confidence-bar {
  flex: 1;
  height: 4px;
  background: #F0F0F0;
  border-radius: 2px;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  background: linear-gradient(90deg, #FF6B35, #FF9800);
  border-radius: 2px;
  transition: width 0.3s ease;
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
  .predictions-grid {
    grid-template-columns: 1fr;
  }

  .summary-bar {
    flex-direction: column;
    gap: 8px;
  }

  .summary-divider {
    width: 100%;
    height: 1px;
  }
}
</style>
