<template>
  <Teleport to="body">
    <Transition name="dialog-fade">
      <div v-if="visible" class="dialog-overlay" @click.self="handleCancel">
        <div class="dialog-panel" :class="'dialog-' + type">
          <div class="dialog-header">
            <div class="dialog-icon">
              <!-- Danger -->
              <svg v-if="type === 'danger'" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
                <line x1="12" y1="9" x2="12" y2="13"></line>
                <line x1="12" y1="17" x2="12.01" y2="17"></line>
              </svg>
              <!-- Warning -->
              <svg v-else-if="type === 'warning'" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="8" x2="12" y2="12"></line>
                <line x1="12" y1="16" x2="12.01" y2="16"></line>
              </svg>
              <!-- Info -->
              <svg v-else viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="16" x2="12" y2="12"></line>
                <line x1="12" y1="8" x2="12.01" y2="8"></line>
              </svg>
            </div>
            <h3 class="dialog-title">{{ title }}</h3>
          </div>
          <p class="dialog-message">{{ message }}</p>
          <div class="dialog-actions">
            <button class="dialog-btn cancel" @click="handleCancel">
              {{ cancelText }}
            </button>
            <button class="dialog-btn confirm" :class="'btn-' + type" @click="handleConfirm">
              {{ confirmText }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
const props = defineProps({
  visible: { type: Boolean, default: false },
  title: { type: String, default: 'Confirm Action' },
  message: { type: String, default: 'Are you sure you want to proceed?' },
  confirmText: { type: String, default: 'Confirm' },
  cancelText: { type: String, default: 'Cancel' },
  type: { type: String, default: 'warning' } // 'danger' | 'warning' | 'info'
})

const emit = defineEmits(['confirm', 'cancel'])

const handleConfirm = () => {
  emit('confirm')
}

const handleCancel = () => {
  emit('cancel')
}
</script>

<style scoped>
.dialog-overlay {
  position: fixed;
  inset: 0;
  z-index: 10001;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(4px);
}

.dialog-panel {
  width: 100%;
  max-width: 400px;
  margin: 16px;
  padding: 24px;
  background: var(--bg-raised, #111116);
  border: 1px solid var(--border-visible, rgba(255, 255, 255, 0.12));
  border-radius: var(--radius, 8px);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.4);
  font-family: var(--font-body, 'Inter', system-ui, sans-serif);
}

.dialog-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.dialog-icon {
  flex-shrink: 0;
}

.dialog-danger .dialog-icon {
  color: var(--danger, #e85d4a);
}

.dialog-warning .dialog-icon {
  color: var(--accent, #e8a020);
}

.dialog-info .dialog-icon {
  color: var(--info, #5b8def);
}

.dialog-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary, #ededec);
  margin: 0;
}

.dialog-message {
  font-size: 13px;
  color: var(--text-secondary, #9a9890);
  line-height: 1.6;
  margin: 0 0 20px 0;
  padding-left: 34px;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.dialog-btn {
  padding: 8px 18px;
  font-size: 13px;
  font-weight: 600;
  border-radius: var(--radius-sm, 6px);
  cursor: pointer;
  transition: all 0.2s;
  border: none;
  font-family: inherit;
}

.dialog-btn.cancel {
  background: var(--bg-surface, #1a1a21);
  color: var(--text-secondary, #9a9890);
  border: 1px solid var(--border-visible, rgba(255, 255, 255, 0.12));
}

.dialog-btn.cancel:hover {
  color: var(--text-primary, #ededec);
  border-color: var(--text-tertiary, #5a5955);
}

.dialog-btn.confirm.btn-danger {
  background: var(--danger, #e85d4a);
  color: #fff;
}

.dialog-btn.confirm.btn-danger:hover {
  opacity: 0.85;
}

.dialog-btn.confirm.btn-warning {
  background: var(--accent, #e8a020);
  color: #000;
}

.dialog-btn.confirm.btn-warning:hover {
  opacity: 0.85;
}

.dialog-btn.confirm.btn-info {
  background: var(--info, #5b8def);
  color: #fff;
}

.dialog-btn.confirm.btn-info:hover {
  opacity: 0.85;
}

/* Transition */
.dialog-fade-enter-active {
  transition: all 0.2s ease-out;
}

.dialog-fade-leave-active {
  transition: all 0.15s ease-in;
}

.dialog-fade-enter-from,
.dialog-fade-leave-to {
  opacity: 0;
}

.dialog-fade-enter-from .dialog-panel {
  transform: scale(0.95);
}

.dialog-fade-leave-to .dialog-panel {
  transform: scale(0.95);
}
</style>
