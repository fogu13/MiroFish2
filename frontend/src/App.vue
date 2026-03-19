<template>
  <ToastNotification />
  <router-view />
</template>

<script setup>
import ToastNotification from './components/ToastNotification.vue'
</script>

<style>
/* Global style reset */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

:root {
  --bg-primary: #0a0a0c;
  --bg-raised: #111116;
  --bg-surface: #1a1a21;
  --bg-overlay: #222230;
  --text-primary: #ededec;
  --text-secondary: #9a9890;
  --text-tertiary: #5a5955;
  --accent: #e8a020;
  --accent-hover: #f0b030;
  --accent-dim: rgba(232, 160, 32, 0.12);
  --accent-glow: rgba(232, 160, 32, 0.06);
  --success: #4acea0;
  --danger: #e85d4a;
  --info: #5b8def;
  --border-subtle: rgba(255, 255, 255, 0.06);
  --border-visible: rgba(255, 255, 255, 0.12);
  --font-display: 'Space Grotesk', system-ui, sans-serif;
  --font-body: 'Inter', 'Space Grotesk', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --radius: 8px;
  --radius-sm: 6px;
}

#app {
  font-family: var(--font-body);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: var(--text-primary);
  background-color: var(--bg-primary);
}

/* Scrollbar styles */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: var(--bg-primary);
}

::-webkit-scrollbar-thumb {
  background: var(--text-tertiary);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--text-secondary);
}

/* Global button styles */
button {
  font-family: inherit;
}

/* Selection */
::selection {
  background: var(--accent-dim);
  color: var(--accent);
}
</style>
