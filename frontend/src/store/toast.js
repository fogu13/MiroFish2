import { reactive } from 'vue'

const state = reactive({
  toasts: []
})

let nextId = 0

export function showToast(message, type = 'info', duration = 5000) {
  if (type === 'error' && duration === 5000) {
    duration = 8000
  }
  const id = nextId++
  state.toasts.push({ id, message, type, duration })
  if (duration > 0) {
    setTimeout(() => removeToast(id), duration)
  }
  return id
}

export function removeToast(id) {
  const idx = state.toasts.findIndex(t => t.id === id)
  if (idx !== -1) state.toasts.splice(idx, 1)
}

export function useToasts() {
  return state
}
