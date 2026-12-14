import { readdirSync, statSync } from 'node:fs'
import { join, relative, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'

// Embed the on-disk sizes so the viewer needs no extra request before showing progress.
const models = fileURLToPath(new URL('./public/models/', import.meta.url))
const modelBytes: Record<string, number> = {}
for (const entry of readdirSync(models, { recursive: true, withFileTypes: true })) {
  if (!entry.isFile() || !entry.name.endsWith('.glb')) continue
  const path = join(entry.parentPath, entry.name)
  const name = relative(models, path).split(sep).join('/').slice(0, -4)
  modelBytes[name] = statSync(path).size
}

export default defineConfig({
  // Only the app is an entry point. Reference pages under qa/ can include
  // vendor-only imports that would force a reload during model download.
  optimizeDeps: { entries: ['index.html'] },
  define: { __MODEL_BYTES__: JSON.stringify(modelBytes) },
})
