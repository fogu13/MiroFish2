<template>
  <div class="feedback-panel">
    <!-- Phase Header -->
    <div class="phase-header-card">
      <div class="phase-icon-wrap feedback">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
      </div>
      <div class="phase-header-text">
        <h2 class="phase-title">Real-World Feedback</h2>
        <p class="phase-desc">Upload real market feedback data to compare against simulation predictions. Supports CSV bulk upload or manual entry.</p>
      </div>
    </div>

    <!-- Tabs -->
    <div class="tab-bar">
      <button
        class="tab-btn"
        :class="{ active: activeTab === 'csv' }"
        @click="activeTab = 'csv'"
      >
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
          <polyline points="14 2 14 8 20 8"></polyline>
        </svg>
        Upload CSV
      </button>
      <button
        class="tab-btn"
        :class="{ active: activeTab === 'manual' }"
        @click="activeTab = 'manual'"
      >
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
          <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
        </svg>
        Manual Entry
      </button>
    </div>

    <!-- CSV Upload Tab -->
    <div v-if="activeTab === 'csv'" class="tab-content">
      <!-- Drop Zone -->
      <div
        class="drop-zone"
        :class="{ 'is-dragging': isDragging, 'has-file': selectedFile }"
        @dragover.prevent="isDragging = true"
        @dragleave.prevent="isDragging = false"
        @drop.prevent="handleDrop"
        @click="triggerFileInput"
      >
        <input
          ref="fileInput"
          type="file"
          accept=".csv"
          @change="handleFileSelect"
          style="display: none"
        />
        <div v-if="!selectedFile" class="drop-content">
          <svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="17 8 12 3 7 8"></polyline>
            <line x1="12" y1="3" x2="12" y2="15"></line>
          </svg>
          <p class="drop-text">Drag & drop a CSV file here, or click to browse</p>
          <p class="drop-hint">Supported format: .csv</p>
        </div>
        <div v-else class="file-info">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
            <polyline points="14 2 14 8 20 8"></polyline>
          </svg>
          <div class="file-detail">
            <span class="file-name">{{ selectedFile.name }}</span>
            <span class="file-size">{{ formatFileSize(selectedFile.size) }}</span>
          </div>
          <button class="remove-file" @click.stop="selectedFile = null">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
      </div>

      <!-- CSV Format Example -->
      <div class="format-example">
        <span class="example-label">Expected CSV format</span>
        <div class="code-block">
          <code>segment,dimension,metric_name,value,direction,description
"Young Adults","Brand Perception","Awareness Score",0.72,"positive","Increased awareness after campaign"
"Professionals","Purchase Intent","Conversion Rate",0.45,"negative","Lower than expected conversion"</code>
        </div>
      </div>

      <!-- Upload Button -->
      <button
        class="action-btn primary full-width"
        :disabled="!selectedFile || isUploading"
        @click="uploadCsv"
      >
        <span v-if="isUploading" class="spinner-sm"></span>
        <span v-else>Upload CSV</span>
      </button>

      <!-- Upload Result -->
      <div v-if="uploadResult" class="upload-result">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
          <polyline points="22 4 12 14.01 9 11.01"></polyline>
        </svg>
        <span>{{ uploadResult }}</span>
      </div>
    </div>

    <!-- Manual Entry Tab -->
    <div v-if="activeTab === 'manual'" class="tab-content">
      <!-- Entry Form -->
      <div class="entry-form">
        <div class="form-row two-col">
          <div class="form-field">
            <label class="field-label">Segment</label>
            <input v-model="manualEntry.segment" type="text" class="field-input" placeholder="e.g. Young Adults" />
          </div>
          <div class="form-field">
            <label class="field-label">Dimension</label>
            <select v-model="manualEntry.dimension" class="field-input">
              <option value="">Select dimension</option>
              <option value="Brand Perception">Brand Perception</option>
              <option value="Purchase Intent">Purchase Intent</option>
              <option value="Sentiment">Sentiment</option>
              <option value="Engagement">Engagement</option>
              <option value="Awareness">Awareness</option>
              <option value="Other">Other</option>
            </select>
          </div>
        </div>
        <div class="form-row two-col">
          <div class="form-field">
            <label class="field-label">Metric Name</label>
            <input v-model="manualEntry.metric_name" type="text" class="field-input" placeholder="e.g. Awareness Score" />
          </div>
          <div class="form-field">
            <label class="field-label">Value</label>
            <input v-model.number="manualEntry.value" type="number" step="0.01" class="field-input" placeholder="0.0 - 1.0" />
          </div>
        </div>
        <div class="form-row two-col">
          <div class="form-field">
            <label class="field-label">Direction</label>
            <select v-model="manualEntry.direction" class="field-input">
              <option value="">Select direction</option>
              <option value="positive">Positive</option>
              <option value="negative">Negative</option>
              <option value="neutral">Neutral</option>
              <option value="mixed">Mixed</option>
            </select>
          </div>
          <div class="form-field">
            <label class="field-label">&nbsp;</label>
            <button class="action-btn secondary full-width" @click="addPendingEntry" :disabled="!isEntryValid">
              + Add Entry
            </button>
          </div>
        </div>
        <div class="form-row">
          <div class="form-field full">
            <label class="field-label">Description</label>
            <textarea v-model="manualEntry.description" class="field-textarea" rows="2" placeholder="Brief description of the feedback..."></textarea>
          </div>
        </div>
      </div>

      <!-- Pending Entries -->
      <div v-if="pendingEntries.length > 0" class="pending-section">
        <div class="pending-header">
          <span class="pending-title">Pending Entries</span>
          <span class="pending-count">{{ pendingEntries.length }}</span>
        </div>
        <div class="pending-list">
          <div v-for="(entry, idx) in pendingEntries" :key="idx" class="pending-chip">
            <div class="chip-content">
              <span class="chip-segment">{{ entry.segment }}</span>
              <span class="chip-metric">{{ entry.metric_name }}</span>
              <span class="chip-value mono">{{ entry.value }}</span>
              <span class="chip-direction" :class="'dir-' + entry.direction">{{ entry.direction }}</span>
            </div>
            <button class="chip-remove" @click="removePendingEntry(idx)">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
        </div>
        <button
          class="action-btn primary full-width"
          :disabled="pendingEntries.length === 0 || isSubmitting"
          @click="submitManualEntries"
        >
          <span v-if="isSubmitting" class="spinner-sm"></span>
          <span v-else>Submit All ({{ pendingEntries.length }})</span>
        </button>
      </div>
    </div>

    <!-- Existing Feedback Section -->
    <div v-if="feedback.length > 0" class="existing-section">
      <div class="section-divider"></div>
      <div class="section-header">
        <span class="section-title">Existing Feedback</span>
        <div class="section-stats">
          <span class="stat-tag">{{ feedback.length }} entries</span>
          <span v-for="(count, source) in sourceBreakdown" :key="source" class="stat-tag source">
            {{ source }}: {{ count }}
          </span>
        </div>
      </div>

      <div class="feedback-table">
        <div class="table-header">
          <span class="th">Segment</span>
          <span class="th">Dimension</span>
          <span class="th">Metric</span>
          <span class="th">Value</span>
          <span class="th">Direction</span>
          <span class="th">Source</span>
          <span class="th actions">Actions</span>
        </div>
        <div
          v-for="(entry, idx) in feedback"
          :key="entry.feedback_id || idx"
          class="table-row"
        >
          <span class="td">{{ entry.segment || '-' }}</span>
          <span class="td">{{ entry.dimension || '-' }}</span>
          <span class="td">{{ entry.metric_name || '-' }}</span>
          <span class="td mono">{{ formatValue(entry.value) }}</span>
          <span class="td">
            <span class="dir-tag" :class="'dir-' + (entry.direction || 'neutral')">{{ entry.direction || 'neutral' }}</span>
          </span>
          <span class="td">
            <span class="source-badge" :class="entry.source || 'manual'">{{ entry.source || 'manual' }}</span>
          </span>
          <span class="td actions">
            <button class="delete-btn" @click="confirmDeleteFeedback(entry)" :disabled="isDeleting">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
            </button>
          </span>
        </div>
      </div>

      <!-- Segment Summary -->
      <div v-if="Object.keys(segmentBreakdown).length > 0" class="segment-summary">
        <span class="summary-label-sm">By Segment:</span>
        <span v-for="(count, seg) in segmentBreakdown" :key="seg" class="segment-chip">
          {{ seg }} ({{ count }})
        </span>
      </div>
    </div>

    <!-- Delete Confirmation Dialog -->
    <ConfirmDialog
      :visible="showDeleteConfirm"
      title="Delete Feedback Entry"
      message="Are you sure you want to delete this feedback entry? This action cannot be undone."
      confirmText="Delete"
      type="danger"
      @confirm="deleteFeedbackEntry"
      @cancel="cancelDelete"
    />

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
import { uploadCsvFeedback, submitManualFeedback, deleteFeedback } from '../api/feedback'
import { showToast } from '../store/toast'
import ConfirmDialog from './ConfirmDialog.vue'

const props = defineProps({
  simulationId: { type: String, required: true },
  feedback: { type: Array, default: () => [] }
})

const emit = defineEmits(['feedback-uploaded', 'feedback-deleted'])

// State
const activeTab = ref('csv')
const isDragging = ref(false)
const selectedFile = ref(null)
const isUploading = ref(false)
const isSubmitting = ref(false)
const isDeleting = ref(false)
const uploadResult = ref('')
const error = ref('')
const fileInput = ref(null)

// Manual entry
const manualEntry = ref({
  segment: '',
  dimension: '',
  metric_name: '',
  value: null,
  direction: '',
  description: ''
})
const pendingEntries = ref([])

// Confirm dialog state
const showDeleteConfirm = ref(false)
const entryToDelete = ref(null)

// Computed
const isEntryValid = computed(() => {
  return manualEntry.value.segment && manualEntry.value.metric_name && manualEntry.value.value !== null && manualEntry.value.value !== ''
})

const sourceBreakdown = computed(() => {
  const sources = {}
  props.feedback.forEach(f => {
    const src = f.source || 'manual'
    sources[src] = (sources[src] || 0) + 1
  })
  return sources
})

const segmentBreakdown = computed(() => {
  const segs = {}
  props.feedback.forEach(f => {
    const seg = f.segment || 'Unknown'
    segs[seg] = (segs[seg] || 0) + 1
  })
  return segs
})

// Methods
const triggerFileInput = () => {
  if (!selectedFile.value) {
    fileInput.value?.click()
  }
}

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file && file.name.endsWith('.csv')) {
    selectedFile.value = file
  }
}

const handleDrop = (e) => {
  isDragging.value = false
  const file = e.dataTransfer.files[0]
  if (file && file.name.endsWith('.csv')) {
    selectedFile.value = file
  }
}

const formatFileSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1048576).toFixed(1) + ' MB'
}

const formatValue = (value) => {
  if (value === undefined || value === null) return '-'
  if (typeof value === 'number') {
    return value <= 1 && value >= 0 ? (value * 100).toFixed(0) + '%' : value.toFixed(2)
  }
  return String(value)
}

const uploadCsv = async () => {
  if (!selectedFile.value) return
  isUploading.value = true
  error.value = ''
  uploadResult.value = ''

  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    formData.append('simulation_id', props.simulationId)

    const res = await uploadCsvFeedback(formData)
    if (res.success) {
      const count = res.data?.count || res.data?.entries?.length || 0
      uploadResult.value = `Successfully imported ${count} feedback entries`
      selectedFile.value = null
      emit('feedback-uploaded')
    } else {
      throw new Error(res.error || 'Upload failed')
    }
  } catch (err) {
    error.value = `CSV upload failed: ${err.message}`
  } finally {
    isUploading.value = false
  }
}

const addPendingEntry = () => {
  if (!isEntryValid.value) return
  pendingEntries.value.push({ ...manualEntry.value })
  manualEntry.value = {
    segment: manualEntry.value.segment,
    dimension: manualEntry.value.dimension,
    metric_name: '',
    value: null,
    direction: '',
    description: ''
  }
}

const removePendingEntry = (idx) => {
  pendingEntries.value.splice(idx, 1)
}

const submitManualEntries = async () => {
  if (pendingEntries.value.length === 0) return
  isSubmitting.value = true
  error.value = ''

  try {
    const res = await submitManualFeedback({
      simulation_id: props.simulationId,
      entries: pendingEntries.value
    })
    if (res.success) {
      pendingEntries.value = []
      emit('feedback-uploaded')
    } else {
      throw new Error(res.error || 'Submission failed')
    }
  } catch (err) {
    error.value = `Manual submission failed: ${err.message}`
  } finally {
    isSubmitting.value = false
  }
}

const confirmDeleteFeedback = (entry) => {
  entryToDelete.value = entry
  showDeleteConfirm.value = true
}

const cancelDelete = () => {
  showDeleteConfirm.value = false
  entryToDelete.value = null
}

const deleteFeedbackEntry = async () => {
  const entry = entryToDelete.value
  showDeleteConfirm.value = false
  entryToDelete.value = null

  if (!entry?.feedback_id) return
  isDeleting.value = true
  error.value = ''

  try {
    const res = await deleteFeedback(props.simulationId, entry.feedback_id)
    if (res.success) {
      showToast('Feedback entry deleted', 'success')
      emit('feedback-deleted')
    } else {
      throw new Error(res.error || 'Delete failed')
    }
  } catch (err) {
    error.value = `Delete failed: ${err.message}`
    showToast(`Delete failed: ${err.message}`, 'error')
  } finally {
    isDeleting.value = false
  }
}
</script>

<style scoped>
.feedback-panel {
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

.phase-icon-wrap.feedback {
  background: #F3E5F5;
  color: #7B1FA2;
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

/* Tabs */
.tab-bar {
  display: flex;
  gap: 8px;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  font-size: 13px;
  font-weight: 600;
  color: #666;
  background: #F5F5F5;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab-btn:hover {
  background: #E5E5E5;
  border-color: #DDD;
}

.tab-btn.active {
  background: #000;
  color: #FFF;
  border-color: #000;
}

.tab-btn svg { flex-shrink: 0; }

.tab-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* Drop Zone */
.drop-zone {
  border: 2px dashed #DDD;
  border-radius: 8px;
  padding: 32px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s ease;
  background: #FAFAFA;
}

.drop-zone:hover {
  border-color: #999;
}

.drop-zone.is-dragging {
  border-color: #FF6B35;
  background: #FFF8F5;
}

.drop-zone.has-file {
  border-style: solid;
  border-color: #4CAF50;
  background: #F1F8E9;
  cursor: default;
}

.drop-content {
  color: #999;
}

.drop-content svg {
  margin-bottom: 12px;
}

.drop-text {
  font-size: 14px;
  font-weight: 500;
  color: #666;
  margin: 0 0 4px 0;
}

.drop-hint {
  font-size: 12px;
  color: #999;
  margin: 0;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #2E7D32;
}

.file-detail {
  flex: 1;
  text-align: left;
}

.file-name {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.file-size {
  font-size: 12px;
  color: #999;
}

.remove-file {
  width: 28px;
  height: 28px;
  border: 1px solid #E0E0E0;
  background: #FFF;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  transition: all 0.2s;
}

.remove-file:hover {
  border-color: #F44336;
  color: #F44336;
}

/* Format Example */
.format-example {
  background: #F9F9F9;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
  padding: 14px;
}

.example-label {
  display: block;
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 8px;
}

.code-block {
  background: #1F2937;
  padding: 12px;
  border-radius: 4px;
  overflow-x: auto;
}

.code-block code {
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  color: #E5E7EB;
  white-space: pre;
  line-height: 1.6;
}

/* Action Button */
.action-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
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

.action-btn.secondary {
  background: #F5F5F5;
  color: #333;
  border: 1px solid #EAEAEA;
}

.action-btn.secondary:hover:not(:disabled) {
  background: #E5E5E5;
}

.action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.full-width {
  width: 100%;
}

/* Upload Result */
.upload-result {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #E8F5E9;
  border-radius: 6px;
  color: #2E7D32;
  font-size: 13px;
  font-weight: 500;
}

/* Entry Form */
.entry-form {
  background: #FAFAFA;
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.form-row {
  display: flex;
  gap: 12px;
}

.form-row.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.form-field.full {
  width: 100%;
}

.field-label {
  font-size: 11px;
  font-weight: 600;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.field-input,
.field-textarea {
  padding: 10px 12px;
  font-size: 13px;
  border: 1px solid #E0E0E0;
  border-radius: 6px;
  font-family: inherit;
  transition: border-color 0.2s;
  background: #FFF;
}

.field-input:focus,
.field-textarea:focus {
  outline: none;
  border-color: #000;
}

.field-textarea {
  resize: vertical;
  min-height: 60px;
}

/* Pending Section */
.pending-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.pending-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.pending-title {
  font-size: 12px;
  font-weight: 600;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.pending-count {
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  background: #FF6B35;
  color: #FFF;
  padding: 2px 6px;
  border-radius: 10px;
  font-weight: 600;
}

.pending-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.pending-chip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  background: #FFF;
  border: 1px solid #EAEAEA;
  border-radius: 6px;
}

.chip-content {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.chip-segment {
  font-size: 12px;
  font-weight: 600;
  color: #333;
}

.chip-metric {
  font-size: 12px;
  color: #666;
}

.chip-value {
  font-size: 12px;
  font-weight: 600;
  color: #000;
}

.chip-direction {
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  padding: 2px 6px;
  border-radius: 3px;
}

.chip-direction.dir-positive { background: #E8F5E9; color: #2E7D32; }
.chip-direction.dir-negative { background: #FFEBEE; color: #C62828; }
.chip-direction.dir-neutral { background: #F5F5F5; color: #666; }
.chip-direction.dir-mixed { background: #FFF3E0; color: #E65100; }

.chip-remove {
  width: 24px;
  height: 24px;
  border: none;
  background: none;
  cursor: pointer;
  color: #CCC;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  transition: all 0.2s;
}

.chip-remove:hover {
  color: #F44336;
  background: #FFEBEE;
}

/* Existing Feedback Section */
.existing-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section-divider {
  height: 1px;
  background: #EAEAEA;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.section-title {
  font-size: 14px;
  font-weight: 700;
  color: #000;
}

.section-stats {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.stat-tag {
  font-size: 10px;
  font-weight: 600;
  color: #666;
  background: #F0F0F0;
  padding: 3px 8px;
  border-radius: 10px;
}

.stat-tag.source {
  color: #1565C0;
  background: #E3F2FD;
}

/* Feedback Table */
.feedback-table {
  border: 1px solid #EAEAEA;
  border-radius: 8px;
  overflow: hidden;
}

.table-header {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr 0.6fr 0.7fr 0.6fr 0.4fr;
  gap: 8px;
  padding: 10px 14px;
  background: #F5F5F5;
  border-bottom: 1px solid #EAEAEA;
}

.th {
  font-size: 10px;
  font-weight: 600;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.th.actions {
  text-align: center;
}

.table-row {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr 0.6fr 0.7fr 0.6fr 0.4fr;
  gap: 8px;
  padding: 10px 14px;
  border-bottom: 1px solid #F5F5F5;
  align-items: center;
  transition: background 0.15s;
}

.table-row:hover {
  background: #FAFAFA;
}

.table-row:last-child {
  border-bottom: none;
}

.td {
  font-size: 12px;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.td.actions {
  text-align: center;
}

.dir-tag {
  font-size: 10px;
  font-weight: 600;
  text-transform: capitalize;
  padding: 2px 6px;
  border-radius: 3px;
}

.dir-tag.dir-positive { background: #E8F5E9; color: #2E7D32; }
.dir-tag.dir-negative { background: #FFEBEE; color: #C62828; }
.dir-tag.dir-neutral { background: #F5F5F5; color: #666; }
.dir-tag.dir-mixed { background: #FFF3E0; color: #E65100; }

.source-badge {
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  padding: 2px 6px;
  border-radius: 3px;
  letter-spacing: 0.3px;
}

.source-badge.csv { background: #E3F2FD; color: #1565C0; }
.source-badge.manual { background: #F3E5F5; color: #7B1FA2; }
.source-badge.api { background: #FFF3E0; color: #E65100; }

.delete-btn {
  width: 28px;
  height: 28px;
  border: 1px solid #E0E0E0;
  background: #FFF;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  transition: all 0.2s;
}

.delete-btn:hover:not(:disabled) {
  border-color: #F44336;
  color: #F44336;
  background: #FFEBEE;
}

.delete-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Segment Summary */
.segment-summary {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  padding: 10px 0;
}

.summary-label-sm {
  font-size: 11px;
  color: #999;
  font-weight: 500;
}

.segment-chip {
  font-size: 11px;
  color: #333;
  background: #F5F5F5;
  padding: 3px 10px;
  border-radius: 10px;
}

/* Spinner */
.spinner-sm {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #FFF;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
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
  .form-row.two-col {
    grid-template-columns: 1fr;
  }

  .table-header,
  .table-row {
    grid-template-columns: 1fr 1fr 1fr 0.5fr;
  }

  .table-header .th:nth-child(n+5),
  .table-row .td:nth-child(n+5) {
    display: none;
  }
}
</style>
