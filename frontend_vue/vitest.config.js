import { fileURLToPath } from 'node:url'
import { mergeConfig, defineConfig, configDefaults } from 'vitest/config'
import viteConfig from './vite.config.js'

export default mergeConfig(
  viteConfig,
  defineConfig({
    test: {
      environment: 'jsdom',
      // jsdom disables localStorage for opaque origins (about:blank).
      // A stable origin gives browser-like storage in Node 26+ test workers.
      environmentOptions: {
        jsdom: { url: 'http://localhost/' },
      },
      // Windows CI and cold jsdom workers can exceed Vitest's 5s default.
      testTimeout: 15000,
      hookTimeout: 15000,
      exclude: [...configDefaults.exclude, 'e2e/**', 'tests/**'],
      root: fileURLToPath(new URL('./', import.meta.url)),
    },
  }),
)
