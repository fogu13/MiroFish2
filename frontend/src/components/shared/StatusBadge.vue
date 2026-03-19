<template>
  <span class="status-badge" :class="status" role="status" :aria-label="`Status: ${displayLabel}`">
    <span class="status-dot" aria-hidden="true"></span>
    <span class="status-label">{{ displayLabel }}</span>
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: {
    type: String,
    required: true,
    validator: (val) => ['ready', 'processing', 'completed', 'error', 'waiting'].includes(val)
  },
  label: {
    type: String,
    default: ''
  }
})

const defaultLabels = {
  ready: 'Ready',
  processing: 'Processing',
  completed: 'Completed',
  error: 'Error',
  waiting: 'Waiting'
}

const displayLabel = computed(() => props.label || defaultLabels[props.status] || props.status)
</script>

<style scoped>
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #666;
  font-weight: 500;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #CCC;
  flex-shrink: 0;
}

.status-badge.ready .status-dot {
  background: #4CAF50;
}

.status-badge.processing .status-dot {
  background: #FF9800;
  animation: pulse-dot 1s infinite;
}

.status-badge.completed .status-dot {
  background: #4CAF50;
}

.status-badge.error .status-dot {
  background: #F44336;
}

.status-badge.waiting .status-dot {
  background: #9E9E9E;
  animation: pulse-dot 1.5s infinite;
}

@keyframes pulse-dot {
  50% { opacity: 0.4; }
}
</style>
