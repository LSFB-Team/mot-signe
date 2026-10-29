import {defineConfig} from 'vite'
import {svelte} from '@sveltejs/vite-plugin-svelte'

// https://vitejs.dev/config/
export default defineConfig(({mode}) => {
    if (mode === 'main') {
        return {
            publicDir: 'static/main',
            build: {
                rollupOptions: {
                    input: {
                        popup: 'popup.html',
                        options: 'options.html',
                    },
                    output: {
                        format: 'esm',
                        dir: 'dist',
                        entryFileNames: '[name].js',
                        chunkFileNames: '[name].js',
                        assetFileNames: '[name][extname]',
                    },
                },
                sourcemap: true,
            },
            plugins: [
                svelte(),
            ],
        }
    } else if (mode === 'content') {
        return {
            publicDir: 'static/content',
            build: {
                rollupOptions: {
                    input: {
                        contentScript: 'src/content.js',
                    },
                    output: {
                        format: 'iife',
                        dir: 'dist/content',
                        entryFileNames: '[name].js',
                        chunkFileNames: '[name].js',
                        assetFileNames: '[name][extname]',
                    },
                },
                sourcemap: true,
            },
            plugins: [
                svelte({
                    onwarn: (warning, handler) => {
                        if (warning.code === 'a11y-media-has-caption') {
                            return
                        }
                        handler(warning)
                    }
                }),
            ],
        }
    } else if (mode === 'background') {
        return {
            publicDir: 'static/background',
            build: {
                rollupOptions: {
                    input: {
                        backgroundScript: 'src/background.js',
                    },
                    output: {
                        format: 'iife',
                        dir: 'dist/background',
                        entryFileNames: '[name].js',
                        chunkFileNames: '[name].js',
                        assetFileNames: '[name][extname]',
                    },
                },
                sourcemap: true,
            },
            plugins: [
                svelte(),
            ],
        }
    }
})
