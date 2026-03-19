<template>
  <div class="loading-state" v-if="loading">
    <div class="spinner"></div>
    <span class="loading-text">{{ message }}</span>
  </div>
  <div class="empty-state" v-else-if="empty">
    <span class="empty-icon">{{ icon }}</span>
    <span class="empty-text">{{ emptyMessage }}</span>
  </div>
  <div class="error-state" v-else-if="error">
    <span class="error-icon-display">!</span>
    <span class="error-text">{{ errorMessage }}</span>
    <button v-if="retryable" class="retry-btn" @click="$emit('retry')">Retry</button>
  </div>
</template>

<script setup>
defineProps({
  loading: { type: Boolean, default: false },
  empty: { type: Boolean, default: false },
  error: { type: Boolean, default: false },
  message: { type: String, default: 'Loading...' },
  emptyMessage: { type: String, default: 'No data found' },
  errorMessage: { type: String, default: 'Failed to load data' },
  icon: { type: String, default: '--' },
  retryable: { type: Boolean, default: false }
})

defineEmits(['retry'])
</script>

<style scoped>
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  gap: 16px;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid var(--border-visible, rgba(255, 255, 255, 0.12));
  border-top-color: var(--accent, #e8a020);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  font-size: 13px;
  color: var(--text-secondary, #9a9890);
  font-weight: 500;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  gap: 12px;
}

.empty-icon {
  font-size: 32px;
  opacity: 0.5;
}

.empty-text {
  font-size: 14px;
  color: var(--text-secondary, #9a9890);
  text-align: center;
  line-height: 1.5;
}

.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  gap: 12px;
}

.error-icon-display {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(232, 93, 74, 0.12);
  color: var(--danger, #e85d4a);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 700;
}

.error-text {
  font-size: 14px;
  color: var(--danger, #e85d4a);
  text-align: center;
  line-height: 1.5;
}

.retry-btn {
  margin-top: 4px;
  padding: 8px 20px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary, #ededec);
  background: var(--bg-surface, #1a1a21);
  border: 1px solid var(--border-visible, rgba(255, 255, 255, 0.12));
  border-radius: var(--radius-sm, 6px);
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.retry-btn:hover {
  border-color: var(--accent, #e8a020);
  color: var(--accent, #e8a020);
}
</style>
