export const movementNames = { receipt: 'Надходження', shipment: 'Відвантаження', write_off: 'Списання' }
export const partnerNames = { supplier: 'Постачальник', customer: 'Покупець', both: 'Постачальник і покупець' }
export const roleNames = { admin: 'Адміністратор', employee: 'Працівник складу' }
export const today = () => new Date().toISOString().slice(0, 10)
export const monthStart = () => `${today().slice(0, 7)}-01`
export const money = value => `${new Intl.NumberFormat('uk-UA', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Number(value))} грн`
export const number = value => new Intl.NumberFormat('uk-UA').format(Number(value))
export const dateTime = value => value ? new Intl.DateTimeFormat('uk-UA', { dateStyle: 'short', timeStyle: 'short', timeZone: 'UTC' }).format(new Date(value)) : '—'
export const dateOnly = value => value ? value.slice(0, 10).split('-').reverse().join('.') : '—'
export const query = values => new URLSearchParams(Object.entries(values).filter(([, value]) => value !== '' && value !== null && value !== undefined)).toString()

export function downloadCsv(filename, headers, rows) {
  const cell = value => {
    let text = String(value ?? '')
    if (typeof value === 'string' && /^[=+\-@\t\r\n]/.test(text) && !/^-?\d+(\.\d+)?$/.test(text)) text = `'${text}`
    return `"${text.replaceAll('"', '""')}"`
  }
  const content = '\uFEFF' + [headers, ...rows].map(row => row.map(cell).join(';')).join('\r\n')
  const url = URL.createObjectURL(new Blob([content], { type: 'text/csv;charset=utf-8;' }))
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
