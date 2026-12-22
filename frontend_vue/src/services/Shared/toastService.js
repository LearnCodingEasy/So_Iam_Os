let toastInstance = null
const queue = []

export function registerToastInstance(instance) {
  toastInstance = instance
  // تفريغ أي تنبيهات طُلبت قبل تركيب الـ Toast
  while (queue.length > 0) {
    const payload = queue.shift()
    toastInstance.add(payload)
  }
}

export function unregisterToastInstance() {
  toastInstance = null
}

export function notify(severity = 'info', summary = '', detail = '', options = {}) {
  const payload = {
    severity, // 'success' | 'info' | 'warn' | 'error' | 'secondary' | 'contrast'
    summary,
    detail,
    life: options.life ?? 10000,
    closable: options.closable ?? true,
    group: options.group,
  }

  if (!toastInstance) {
    queue.push(payload)
    return
  }

  toastInstance.add(payload)
}

// اختصارات مريحة للاستخدام السريع
export const toastNotify = {
  success: (summary, detail = '', options) => notify('success', summary, detail, options),
  info: (summary, detail = '', options) => notify('info', summary, detail, options),
  warn: (summary, detail = '', options) => notify('warn', summary, detail, options),
  error: (summary, detail = '', options) => notify('error', summary, detail, options),
}
