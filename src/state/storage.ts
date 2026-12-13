// A blocked storage API can throw even on read. Keep failed writes available
// for this page, including a manual theme choice when the system theme changes.
const unsaved = new Map<string, string>()

export function readPreference(key: string) {
  const value = unsaved.get(key)
  if (value !== undefined) return value
  try {
    return localStorage.getItem(key)
  } catch {
    return null
  }
}

export function savePreference(key: string, value: string) {
  try {
    localStorage.setItem(key, value)
    unsaved.delete(key)
  } catch {
    unsaved.set(key, value)
  }
}
