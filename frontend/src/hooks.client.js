import { AppError, UNKNOWN_ERROR_MESSAGE } from '$lib/errors/app-error.js'

/**
 * Prepares the errors thrown while navigating (in a `load` function, or by SvelteKit itself)
 * for `+error.svelte`.
 *
 * - App errors (`error(...)`) and framework errors (unknown route...) are already safe: kept as is.
 * - Unknown errors are logged. `AppError`s keep their message (written for the user, see `app-error.js`),
 *   with a 503 status for network errors; other errors get a generic French message.
 *
 * @type {import('@sveltejs/kit/hooks').HandleClientError}
 */
export function handleError({ kind, error }) {
    if (kind !== 'unknown') {
        return
    }
    console.error(error)
    if (error instanceof AppError) {
        return { status: error.status ?? 503, message: error.message }
    }
    return { message: UNKNOWN_ERROR_MESSAGE }
}
