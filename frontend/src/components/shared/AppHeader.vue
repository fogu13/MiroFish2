<template>
  <header class="app-header" role="banner" aria-label="Application header">
    <div class="header-left">
      <div
        class="brand"
        @click="$router.push('/')"
        role="link"
        tabindex="0"
        aria-label="Go to home page"
        @keydown.enter="$router.push('/')"
      >MIROFISH</div>
    </div>

    <nav class="header-center" aria-label="View mode switcher">
      <div class="view-switcher" role="tablist">
        <button
          v-for="mode in ['graph', 'split', 'workbench']"
          :key="mode"
          class="switch-btn"
          :class="{ active: modelValue === mode }"
          role="tab"
          :aria-selected="modelValue === mode"
          :aria-label="`Switch to ${mode} view`"
          @click="$emit('update:modelValue', mode)"
        >
          {{ { graph: 'Graph', split: 'Split', workbench: 'Workbench' }[mode] }}
        </button>
      </div>
    </nav>

    <div class="header-right">
      <div class="workflow-step" aria-label="Current workflow step">
        <span class="step-num">Step {{ stepNumber }}/{{ totalSteps }}</span>
        <span class="step-name">{{ stepName }}</span>
      </div>
      <div class="step-divider" aria-hidden="true"></div>
      <slot name="header-actions"></slot>
      <span class="status-indicator" :class="status" role="status" :aria-label="`Status: ${statusLabel}`">
        <span class="dot" aria-hidden="true"></span>
        {{ statusLabel }}
      </span>
    </div>
  </header>
</template>

<script setup>
const props = defineProps({
  modelValue: {
    type: String,
    default: 'split',
    validator: (val) => ['graph', 'split', 'workbench'].includes(val)
  },
  stepNumber: {
    type: Number,
    required: true
  },
  totalSteps: {
    type: Number,
    default: 5
  },
  stepName: {
    type: String,
    required: true
  },
  status: {
    type: String,
    default: 'processing',
    validator: (val) => ['ready', 'processing', 'completed', 'error'].includes(val)
  },
  statusLabel: {
    type: String,
    required: true
  }
})

defineEmits(['update:modelValue'])
</script>

<style scoped>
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
}

.header-left {
  display: flex;
  align-items: center;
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

.view-switcher {
  display: flex;
  background: #F5F5F5;
  padding: 4px;
  border-radius: 6px;
  gap: 4px;
}

.switch-btn {
  border: none;
  background: transparent;
  padding: 6px 16px;
  font-size: 12px;
  font-weight: 600;
  color: #666;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.switch-btn.active {
  background: #FFF;
  color: #000;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.workflow-step {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.step-num {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  color: #999;
}

.step-name {
  font-weight: 700;
  color: #000;
}

.step-divider {
  width: 1px;
  height: 14px;
  background-color: #E0E0E0;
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
.status-indicator.processing .dot { background: #FF5722; animation: pulse 1s infinite; }
.status-indicator.completed .dot { background: #4CAF50; }
.status-indicator.error .dot { background: #F44336; }

@keyframes pulse { 50% { opacity: 0.5; } }
</style>
