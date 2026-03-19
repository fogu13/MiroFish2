<template>
  <div class="main-view">
    <!-- Header -->
    <header class="app-header">
      <div class="header-left">
        <button class="back-btn" @click="goBack">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="15 18 9 12 15 6"></polyline>
          </svg>
        </button>
        <div class="brand" @click="router.push('/')">MIROFISH</div>
      </div>

      <div class="header-center">
        <div class="workflow-phases">
          <div
            v-for="(phase, idx) in phases"
            :key="idx"
            class="phase-item"
            :class="{
              active: activePhase === idx,
              completed: phaseStatuses[idx] === 'complete',
              pending: phaseStatuses[idx] === 'pending'
            }"
            @click="navigateToPhase(idx)"
          >
            <span class="phase-dot">
              <svg v-if="phaseStatuses[idx] === 'complete'" viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="3">
                <polyline points="20 6 9 17 4 12"></polyline>
              </svg>
              <span v-else class="phase-num">{{ idx + 1 }}</span>
            </span>
            <span class="phase-label">{{ phase }}</span>
            <svg v-if="idx < phases.length - 1" class="phase-arrow" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"></polyline>
            </svg>
          </div>
        </div>
      </div>

      <div class="header-right">
        <span class="status-indicator" :class="currentStatus">
          <span class="dot"></span>
          {{ statusText }}
        </span>
      </div>
    </header>

    <!-- Main Content -->
    <main class="content-area">
      <div class="content-scroll">
        <!-- Loading / Error / Empty states -->
        <LoadingState
          :loading="isLoading"
          :error="!!loadError"
          :empty="!isLoading && !loadError && predictions.length === 0 && feedback.length === 0"
          message="Loading feedback loop data..."
          :errorMessage="loadError"
          emptyMessage="No predictions or feedback data found for this simulation. Start by extracting predictions."
          icon="--"
          :retryable="!!loadError"
          @retry="loadAllData"
        />

        <!-- Phase 0: Predictions -->
        <PredictionsList
          v-if="!isLoading && !loadError && activePhase === 0"
          :simulationId="simulationId"
          :reportId="reportId"
          :predictions="predictions"
          @extract="handleExtractPredictions"
          @predictions-loaded="handlePredictionsLoaded"
        />

        <!-- Phase 1: Feedback -->
        <FeedbackUpload
          v-if="!isLoading && !loadError && activePhase === 1"
          :simulationId="simulationId"
          :feedback="feedback"
          @feedback-uploaded="handleFeedbackUploaded"
          @feedback-deleted="handleFeedbackDeleted"
        />

        <!-- Phase 2: Mapping (inline) -->
        <div v-if="!isLoading && !loadError && activePhase === 2" class="mapping-phase">
          <div class="phase-header-card">
            <div class="phase-icon-wrap mapping">
              <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path>
                <polyline points="15 3 21 3 21 9"></polyline>
                <line x1="10" y1="14" x2="21" y2="3"></line>
              </svg>
            </div>
            <div class="phase-header-text">
              <h2 class="phase-title">Map Feedback to Predictions</h2>
              <p class="phase-desc">Automatically match real-world feedback entries to their corresponding simulation predictions using semantic analysis.</p>
            </div>
          </div>

          <div class="mapping-stats" v-if="predictions.length > 0 && feedback.length > 0">
            <div class="stat-card">
              <span class="stat-value mono">{{ predictions.length }}</span>
              <span class="stat-label">Predictions</span>
            </div>
            <div class="stat-card">
              <span class="stat-value mono">{{ feedback.length }}</span>
              <span class="stat-label">Feedback Entries</span>
            </div>
            <div class="stat-card">
              <span class="stat-value mono">{{ mappingSummary?.mapped_count || 0 }}</span>
              <span class="stat-label">Mapped</span>
            </div>
          </div>

          <div v-if="!mappingSummary" class="action-center">
            <p class="action-note" v-if="predictions.length === 0 || feedback.length === 0">
              You need both predictions and feedback entries before mapping. Go back to complete previous phases.
            </p>
            <button
              class="action-btn primary"
              :disabled="isMapping || predictions.length === 0 || feedback.length === 0"
              @click="runMapping"
            >
              <span v-if="isMapping" class="spinner-sm"></span>
              <span v-else>Run Mapping</span>
            </button>
          </div>

          <div v-if="isMapping" class="loading-banner">
            <div class="spinner-sm"></div>
            <span>Mapping feedback entries to predictions...</span>
          </div>

          <div v-if="mappingSummary" class="mapping-result">
            <div class="result-badge success">
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                <polyline points="22 4 12 14.01 9 11.01"></polyline>
              </svg>
              Mapping Complete
            </div>
            <div class="mapping-detail-grid">
              <div class="detail-item">
                <span class="detail-label">Total Mapped</span>
                <span class="detail-value mono">{{ mappingSummary.mapped_count || 0 }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Unmapped Feedback</span>
                <span class="detail-value mono">{{ mappingSummary.unmapped_count || 0 }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Coverage</span>
                <span class="detail-value mono">{{ mappingSummary.coverage ? (mappingSummary.coverage * 100).toFixed(1) + '%' : '-' }}</span>
              </div>
            </div>
          </div>

          <div class="phase-nav">
            <button class="nav-btn secondary" @click="activePhase = 1">Back</button>
            <button class="nav-btn primary" :disabled="!mappingSummary" @click="activePhase = 3">Continue to Calibration</button>
          </div>
        </div>

        <!-- Phase 3: Calibration -->
        <CalibrationDashboard
          v-if="!isLoading && !loadError && activePhase === 3"
          :simulationId="simulationId"
          :calibrationResults="calibrationResults"
          :calibrationSummary="calibrationSummary"
          @run-calibration="handleRunCalibration"
          @calibration-complete="handleCalibrationComplete"
        />

        <!-- Phase 4: Refinement -->
        <RefinementDashboard
          v-if="!isLoading && !loadError && activePhase === 4"
          :simulationId="simulationId"
          :refinement="refinement"
          @generate-refinements="handleGenerateRefinements"
          @refinements-loaded="handleRefinementsLoaded"
        />

        <!-- Phase 5: Recommendations -->
        <RecommendationsDashboard
          v-if="!isLoading && !loadError && activePhase === 5"
          :simulationId="simulationId"
          :recommendations="recommendations"
          :ethicalReview="ethicalReview"
          @generate-recommendations="handleGenerateRecommendations"
          @run-ethical-review="handleRunEthicalReview"
          @recommendations-loaded="handleRecommendationsLoaded"
          @ethical-review-loaded="handleEthicalReviewLoaded"
        />

        <!-- Phase Navigation (for phases 0 and 1) -->
        <div v-if="!isLoading && !loadError && activePhase <= 1" class="phase-nav">
          <button v-if="activePhase > 0" class="nav-btn secondary" @click="activePhase--">Back</button>
          <div v-else></div>
          <button class="nav-btn primary" @click="activePhase++">
            Continue
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"></polyline>
            </svg>
          </button>
        </div>

        <!-- Phase Navigation (for phases 3, 4, 5) -->
        <div v-if="!isLoading && !loadError && activePhase >= 3" class="phase-nav">
          <button class="nav-btn secondary" @click="activePhase--">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="15 18 9 12 15 6"></polyline>
            </svg>
            Back
          </button>
          <button v-if="activePhase < 5" class="nav-btn primary" @click="activePhase++">
            Continue
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"></polyline>
            </svg>
          </button>
        </div>
      </div>
    </main>

    <!-- Error Toast -->
    <Transition name="toast">
      <div v-if="errorMessage" class="error-toast" @click="errorMessage = ''">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"></circle>
          <line x1="15" y1="9" x2="9" y2="15"></line>
          <line x1="9" y1="9" x2="15" y2="15"></line>
        </svg>
        {{ errorMessage }}
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import PredictionsList from '../components/PredictionsList.vue'
import FeedbackUpload from '../components/FeedbackUpload.vue'
import CalibrationDashboard from '../components/CalibrationDashboard.vue'
import RefinementDashboard from '../components/RefinementDashboard.vue'
import RecommendationsDashboard from '../components/RecommendationsDashboard.vue'
import LoadingState from '../components/LoadingState.vue'
import { getPredictions } from '../api/predictions'
import { getFeedback, mapFeedbackToPredictions } from '../api/feedback'
import { getCalibrationResults, getCalibrationSummary } from '../api/calibration'
import { getRefinement } from '../api/refinement'
import { getRecommendations, getEthicalReview } from '../api/recommendations'
import { showToast } from '../store/toast'

const router = useRouter()

const props = defineProps({
  simulationId: { type: String, required: true },
  reportId: { type: String, default: '' }
})

// State
const activePhase = ref(0)
const currentStatus = ref('ready')
const errorMessage = ref('')
const isLoading = ref(true)
const loadError = ref('')

// Data
const predictions = ref([])
const feedback = ref([])
const mappingSummary = ref(null)
const calibrationResults = ref([])
const calibrationSummary = ref(null)
const refinement = ref(null)
const recommendations = ref([])
const ethicalReview = ref(null)
const isMapping = ref(false)

// Phase config
const phases = ['Predictions', 'Feedback', 'Mapping', 'Calibration', 'Refinement', 'Recommendations']

const phaseStatuses = computed(() => {
  return [
    predictions.value.length > 0 ? 'complete' : (activePhase.value === 0 ? 'active' : 'pending'),
    feedback.value.length > 0 ? 'complete' : (activePhase.value === 1 ? 'active' : 'pending'),
    mappingSummary.value ? 'complete' : (activePhase.value === 2 ? 'active' : 'pending'),
    calibrationSummary.value ? 'complete' : (activePhase.value === 3 ? 'active' : 'pending'),
    refinement.value ? 'complete' : (activePhase.value === 4 ? 'active' : 'pending'),
    (recommendations.value.length > 0 && ethicalReview.value) ? 'complete' : (activePhase.value === 5 ? 'active' : 'pending')
  ]
})

const statusText = computed(() => {
  if (currentStatus.value === 'error') return 'Error'
  if (currentStatus.value === 'processing') return 'Processing'
  if (currentStatus.value === 'completed') return 'Completed'
  return 'Ready'
})

// Navigation
const goBack = () => {
  router.back()
}

const navigateToPhase = (idx) => {
  activePhase.value = idx
}

// Data loading
const loadAllData = async () => {
  isLoading.value = true
  loadError.value = ''
  let failCount = 0

  try {
    // Load predictions
    const predRes = await getPredictions(props.simulationId)
    if (predRes.success && predRes.data) {
      predictions.value = predRes.data.predictions || predRes.data || []
    }
  } catch (err) {
    failCount++
    console.warn('No predictions found:', err.message)
  }

  try {
    // Load feedback
    const fbRes = await getFeedback(props.simulationId)
    if (fbRes.success && fbRes.data) {
      feedback.value = fbRes.data.entries || fbRes.data || []
    }
  } catch (err) {
    failCount++
    console.warn('No feedback found:', err.message)
  }

  try {
    // Load calibration results
    const calRes = await getCalibrationResults(props.simulationId)
    if (calRes.success && calRes.data) {
      calibrationResults.value = calRes.data.results || calRes.data || []
    }
  } catch (err) {
    failCount++
    console.warn('No calibration results found:', err.message)
  }

  try {
    // Load calibration summary
    const sumRes = await getCalibrationSummary(props.simulationId)
    if (sumRes.success && sumRes.data) {
      calibrationSummary.value = sumRes.data
    }
  } catch (err) {
    console.warn('No calibration summary found:', err.message)
  }

  try {
    // Load refinement
    const refRes = await getRefinement(props.simulationId)
    if (refRes.success && refRes.data) {
      refinement.value = refRes.data
    }
  } catch (err) {
    console.warn('No refinement found:', err.message)
  }

  try {
    // Load recommendations
    const recsRes = await getRecommendations(props.simulationId)
    if (recsRes.success && recsRes.data) {
      recommendations.value = recsRes.data.recommendations || recsRes.data || []
    }
  } catch (err) {
    console.warn('No recommendations found:', err.message)
  }

  try {
    // Load ethical review
    const ethRes = await getEthicalReview(props.simulationId)
    if (ethRes.success && ethRes.data) {
      ethicalReview.value = ethRes.data
    }
  } catch (err) {
    console.warn('No ethical review found:', err.message)
  }

  // If too many things failed, show error
  if (failCount >= 3) {
    loadError.value = 'Failed to load feedback loop data. Please check your connection and try again.'
    showToast('Failed to load some feedback loop data', 'error')
  }

  isLoading.value = false

  // Auto-navigate to appropriate phase
  if (recommendations.value.length > 0) {
    activePhase.value = 5
  } else if (refinement.value) {
    activePhase.value = 4
  } else if (calibrationSummary.value) {
    activePhase.value = 3
  } else if (feedback.value.length > 0 && predictions.value.length > 0) {
    activePhase.value = 2
  } else if (predictions.value.length > 0) {
    activePhase.value = 1
  }
}

// Event handlers
const handleExtractPredictions = () => {
  currentStatus.value = 'processing'
}

const handlePredictionsLoaded = (preds) => {
  predictions.value = preds
  currentStatus.value = 'ready'
}

const handleFeedbackUploaded = async () => {
  try {
    const fbRes = await getFeedback(props.simulationId)
    if (fbRes.success && fbRes.data) {
      feedback.value = fbRes.data.entries || fbRes.data || []
    }
  } catch (err) {
    setErrorMessage(`Failed to refresh feedback: ${err.message}`)
  }
}

const handleFeedbackDeleted = async () => {
  await handleFeedbackUploaded()
}

const runMapping = async () => {
  isMapping.value = true
  currentStatus.value = 'processing'
  try {
    const res = await mapFeedbackToPredictions({ simulation_id: props.simulationId })
    if (res.success && res.data) {
      mappingSummary.value = res.data
    } else {
      throw new Error(res.error || 'Mapping failed')
    }
  } catch (err) {
    setErrorMessage(`Mapping failed: ${err.message}`)
  } finally {
    isMapping.value = false
    currentStatus.value = 'ready'
  }
}

const handleRunCalibration = () => {
  currentStatus.value = 'processing'
}

const handleCalibrationComplete = (data) => {
  if (data.results) calibrationResults.value = data.results
  if (data.summary) calibrationSummary.value = data.summary
  currentStatus.value = 'completed'
}

const handleGenerateRefinements = () => {
  currentStatus.value = 'processing'
}

const handleRefinementsLoaded = (data) => {
  refinement.value = data
  currentStatus.value = 'ready'
}

const handleGenerateRecommendations = () => {
  currentStatus.value = 'processing'
}

const handleRunEthicalReview = () => {
  currentStatus.value = 'processing'
}

const handleRecommendationsLoaded = (data) => {
  recommendations.value = Array.isArray(data) ? data : (data.recommendations || [])
  currentStatus.value = 'ready'
}

const handleEthicalReviewLoaded = (data) => {
  ethicalReview.value = data
  currentStatus.value = 'completed'
}

// Auto-dismiss error toast after 6 seconds
let errorTimer = null
const setErrorMessage = (msg) => {
  errorMessage.value = msg
  if (errorTimer) clearTimeout(errorTimer)
  if (msg) {
    errorTimer = setTimeout(() => { errorMessage.value = '' }, 6000)
  }
}

// Lifecycle
onMounted(() => {
  loadAllData()
})

onUnmounted(() => {
  if (errorTimer) clearTimeout(errorTimer)
})

watch(() => props.simulationId, (newId) => {
  if (newId) loadAllData()
})
</script>

<style scoped>
.main-view {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #FFF;
  overflow: hidden;
  font-family: 'Space Grotesk', 'Noto Sans SC', system-ui, sans-serif;
}

/* Header */
.app-header {
  height: 60px;
  border-bottom: 1px solid #EAEAEA;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: #FFF;
  z-index: 100;
  position: relative;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.back-btn {
  width: 32px;
  height: 32px;
  border: 1px solid #EAEAEA;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #666;
  transition: all 0.2s;
}

.back-btn:hover {
  border-color: #000;
  color: #000;
}

.brand {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: 1px;
  cursor: pointer;
}

.header-center {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.workflow-phases {
  display: flex;
  align-items: center;
  gap: 4px;
}

.phase-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 12px;
  font-weight: 500;
  color: #999;
}

.phase-item:hover {
  background: #F5F5F5;
}

.phase-item.active {
  color: #000;
  background: #F5F5F5;
}

.phase-item.completed {
  color: #2E7D32;
}

.phase-dot {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  font-weight: 700;
  background: #F0F0F0;
  color: #999;
  flex-shrink: 0;
}

.phase-item.active .phase-dot {
  background: #000;
  color: #FFF;
}

.phase-item.completed .phase-dot {
  background: #E8F5E9;
  color: #2E7D32;
}

.phase-num {
  font-family: 'JetBrains Mono', monospace;
}

.phase-label {
  white-space: nowrap;
}

.phase-arrow {
  color: #DDD;
  flex-shrink: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #666;
  font-weight: 500;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #CCC;
}

.status-indicator.ready .dot { background: #4CAF50; }
.status-indicator.processing .dot { background: #FF9800; animation: pulse 1s infinite; }
.status-indicator.completed .dot { background: #4CAF50; }
.status-indicator.error .dot { background: #F44336; }

@keyframes pulse { 50% { opacity: 0.5; } }

/* Content */
.content-area {
  flex: 1;
  overflow: hidden;
}

.content-scroll {
  height: 100%;
  overflow-y: auto;
  padding: 32px;
  max-width: 960px;
  margin: 0 auto;
}

/* Mono utility */
.mono {
  font-family: 'JetBrains Mono', monospace;
}

/* Mapping Phase */
.mapping-phase {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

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

.phase-icon-wrap.mapping {
  background: #FFF3E0;
  color: #FF6B35;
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

.mapping-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.stat-card {
  text-align: center;
  padding: 16px;
  background: #F9F9F9;
  border-radius: 6px;
  border: 1px solid #EAEAEA;
}

.stat-value {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: #000;
}

.stat-label {
  font-size: 10px;
  color: #999;
  text-transform: uppercase;
  margin-top: 4px;
  display: block;
  letter-spacing: 0.5px;
}

.action-center {
  text-align: center;
  padding: 24px;
}

.action-note {
  font-size: 13px;
  color: #999;
  margin-bottom: 16px;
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

.loading-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: #FFF8E1;
  border: 1px solid #FFE082;
  border-radius: 6px;
  font-size: 13px;
  color: #666;
}

.mapping-result {
  padding: 20px;
  background: #F1F8E9;
  border: 1px solid #C8E6C9;
  border-radius: 8px;
}

.result-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 16px;
}

.result-badge.success {
  color: #2E7D32;
}

.mapping-detail-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-label {
  font-size: 11px;
  color: #666;
}

.detail-value {
  font-size: 18px;
  font-weight: 700;
  color: #000;
}

/* Phase Navigation */
.phase-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 32px;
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

.nav-btn.primary {
  background: #000;
  color: #FFF;
}

.nav-btn.primary:hover:not(:disabled) {
  opacity: 0.8;
}

.nav-btn.primary:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.nav-btn.secondary {
  background: #F5F5F5;
  color: #333;
}

.nav-btn.secondary:hover {
  background: #E5E5E5;
}

/* Spinner */
.spinner-sm {
  width: 16px;
  height: 16px;
  border: 2px solid #E5E5E5;
  border-top-color: #FF5722;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Error Toast */
.error-toast {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: #FFF;
  border: 1px solid #F44336;
  border-radius: 8px;
  color: #D32F2F;
  font-size: 13px;
  font-weight: 500;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  z-index: 200;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(10px);
}

/* Responsive */
@media (max-width: 768px) {
  .content-scroll {
    padding: 16px;
  }

  .workflow-phases {
    display: none;
  }

  .mapping-stats,
  .mapping-detail-grid {
    grid-template-columns: 1fr;
  }
}
</style>
