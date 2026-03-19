<template>
  <div class="panel-layout" :class="{ stacked: isStacked }" role="region" aria-label="Split panel layout">
    <div
      class="panel panel-left"
      :style="leftStyle"
      role="region"
      aria-label="Left panel"
    >
      <slot name="left"></slot>
    </div>
    <div
      class="panel panel-right"
      :style="rightStyle"
      role="region"
      aria-label="Right panel"
    >
      <slot name="right"></slot>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  leftWidth: {
    type: String,
    default: '50%'
  },
  rightWidth: {
    type: String,
    default: '50%'
  },
  viewMode: {
    type: String,
    default: 'split',
    validator: (val) => ['graph', 'split', 'workbench'].includes(val)
  }
})

const isStacked = ref(false)

const checkBreakpoint = () => {
  isStacked.value = window.innerWidth <= 768
}

onMounted(() => {
  checkBreakpoint()
  window.addEventListener('resize', checkBreakpoint)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkBreakpoint)
})

const leftStyle = computed(() => {
  if (isStacked.value) return {}
  if (props.viewMode === 'graph') return { width: '100%', opacity: 1, transform: 'translateX(0)' }
  if (props.viewMode === 'workbench') return { width: '0%', opacity: 0, transform: 'translateX(-20px)' }
  return { width: props.leftWidth, opacity: 1, transform: 'translateX(0)' }
})

const rightStyle = computed(() => {
  if (isStacked.value) return {}
  if (props.viewMode === 'workbench') return { width: '100%', opacity: 1, transform: 'translateX(0)' }
  if (props.viewMode === 'graph') return { width: '0%', opacity: 0, transform: 'translateX(20px)' }
  return { width: props.rightWidth, opacity: 1, transform: 'translateX(0)' }
})
</script>

<style scoped>
.panel-layout {
  flex: 1;
  display: flex;
  position: relative;
  overflow: hidden;
}

.panel {
  height: 100%;
  overflow: hidden;
  transition: width 0.4s cubic-bezier(0.25, 0.8, 0.25, 1), opacity 0.3s ease, transform 0.3s ease;
  will-change: width, opacity, transform;
}

.panel-left {
  border-right: 1px solid #EAEAEA;
}

/* Stacked layout for mobile */
.panel-layout.stacked {
  flex-direction: column;
}

.panel-layout.stacked .panel {
  width: 100% !important;
  opacity: 1 !important;
  transform: none !important;
  height: 50%;
  transition: none;
}

.panel-layout.stacked .panel-left {
  border-right: none;
  border-bottom: 1px solid #EAEAEA;
}
</style>
