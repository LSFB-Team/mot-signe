import adapter from '@sveltejs/adapter-static'
import { sveltekit } from '@sveltejs/kit/vite'
import { defineConfig } from 'vite'

/**
 * Vite configuration of the MOSI frontend.
 *
 * Since SvelteKit 3, the SvelteKit options are given to the `sveltekit(...)` plugin
 * (`svelte.config.js` is no longer supported). Options that don't belong to SvelteKit
 * (e.g. `onwarn`) are forwarded to `vite-plugin-svelte`.
 */
export default defineConfig({
	plugins: [
		sveltekit({
			// The app is a single-page application served as static files.
			adapter: adapter({
				pages: 'build',
				assets: 'build',
				fallback: 'index.html',
				precompress: false,
				strict: true
			}),
			// SvelteKit 3 removed the built-in `$lib` alias (in favour of `#lib`): keep it for the existing imports.
			alias: {
				$lib: 'src/lib'
			},
			onwarn: (warning, handler) => {
				// Accessibility warnings are silenced for now.
				if (warning.code.startsWith('a11y')) return
				handler(warning)
			}
		})
	]
})
