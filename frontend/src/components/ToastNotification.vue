<template>
  <Teleport to="body">
    <div class="toast-container" v-if="state.toasts.length > 0">
      <TransitionGroup name="toast-slide">
        <div
          v-for="toast in state.toasts"
          :key="toast.id"
          class="toast-item"
          :class="'toast-' + toast.type"
        >
          <div class="toast-icon">
            <!-- Success -->
            <svg v-if="toast.type === 'success'" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
              <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
            <!-- Error -->
            <svg v-else-if="toast.type === 'error'" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="15" y1="9" x2="9" y2="15"></line>
              <line x1="9" y1="9" x2="15" y2="15"></line>
            </svg>
            <!-- Warning -->
            <svg v-else-if="toast.type === 'warning'" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
              <line x1="12" y1="9" x2="12" y2="13"></line>
              <line x1="12" y1="17" x2="12.01" y2="17"></line>
            </svg>
            <!-- Info -->
            <svg v-else viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="16" x2="12" y2="12"></line>
              <line x1="12" y1="8" x2="12.01" y2="8"></line>
            </svg>
          </div>
          <span class="toast-message">{{ toast.message }}</span>
          <button class="toast-close" @click="removeToast(toast.id)">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup>
import { useToasts, removeToast } from '../store/toast'

const state = useToasts()
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 16px;
  right: 16px;
  z-index: 10000;
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-width: 420px;
  pointer-events: none;
}

.toast-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px 16px;
  border-radius: var(--radius, 8px);
  background: var(--bg-raised, #111116);
  border: 1px solid var(--border-visible, rgba(255, 255, 255, 0.12));
  color: var(--text-primary, #ededec);
  font-size: 13px;
  font-weight: 500;
  line-height: 1.5;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
  pointer-events: all;
  font-family: var(--font-body, 'Inter', system-ui, sans-serif);
}

.toast-icon {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  margin-top: 1px;
}

.toast-message {
  flex: 1;
  word-break: break-word;
}

.toast-close {
  flex-shrink: 0;
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: none;
  border: none;
  color: var(--text-tertiary, #5a5955);
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.15s;
  margin-top: -1px;
}

.toast-close:hover {
  color: var(--text-primary, #ededec);
  background: rgba(255, 255, 255, 0.08);
}

/* Type-specific styles */
.toast-success {
  border-color: rgba(74, 206, 160, 0.3);
}

.toast-success .toast-icon {
  color: var(--success, #4acea0);
}

.toast-error {
  border-color: rgba(232, 93, 74, 0.3);
}

.toast-error .toast-icon {
  color: var(--danger, #e85d4a);
}

.toast-warning {
  border-color: rgba(232, 160, 32, 0.3);
}

.toast-warning .toast-icon {
  color: var(--accent, #e8a020);
}

.toast-info {
  border-color: rgba(91, 141, 239, 0.3);
}

.toast-info .toast-icon {
  color: var(--info, #5b8def);
}

/* Transition */
.toast-slide-enter-active {
  transition: all 0.3s ease-out;
}

.toast-slide-leave-active {
  transition: all 0.2s ease-in;
}

.toast-slide-enter-from {
  opacity: 0;
  transform: translateX(40px);
}

.toast-slide-leave-to {
  opacity: 0;
  transform: translateX(40px);
}

.toast-slide-move {
  transition: transform 0.3s ease;
}
</style>
