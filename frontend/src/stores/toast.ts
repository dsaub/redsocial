import { defineStore } from 'pinia'

let id = 0

interface Toast {
  id: number
  message: string
  type: string
  timeout: number
}

export const useToastStore = defineStore('toast', {
  state: () => ({
    toasts: [] as Toast[]
  }),

  actions: {
    show(message: string, type = 'primary', timeout = 4000) {
      const toast: Toast = { id: id++, message, type, timeout }

      this.toasts.push(toast)

      setTimeout(() => {
        this.remove(toast.id)
      }, timeout)
    },

    success(msg: string) {
      this.show(msg, 'success')
    },

    error(msg: string) {
      this.show(msg, 'danger')
    },

    info(msg: string) {
      this.show(msg, 'info')
    },

    remove(id: number) {
      this.toasts = this.toasts.filter(t => t.id !== id)
    }
  }
})