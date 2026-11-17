import { AppError } from '$lib/errors/app-error.js'
import { report_error } from '$lib/errors/report-error.js'

/**
 * @template {any[]} A
 * @template R
 * @typedef {(...args: A) => Promise<R>} AsyncAction
 */

/**
 * @typedef {Object} AsyncTaskOptions
 * @property {boolean} [report=true] - If true, failures are reported with `report_error` (danger notification).
 * Set it to false when the component shows `task.error` itself (e.g. a form).
 */

/**
 * Reactive wrapper around an async operation (Command pattern): it runs the operation and exposes
 * its state, so that components can show loading and errors without handling promises themselves.
 *
 * - `run(...args)` never rejects: it resolves to `true` on success, `false` on failure.
 * - `pending`, `error` and `result` are reactive (use them in the markup or in `$derived`).
 * - Only the latest run updates the state: the result of an older, slower run is dropped
 *   (e.g. a search typed quickly can't be overwritten by a previous one).
 *
 * ```js
 * const search = new AsyncTask(search_lexicon_entries)
 * search.run({ search: 'bonjour', page: 1 })
 * // markup: {#if search.pending}...{/if} {search.result?.entries.length}
 *
 * const submit = new AsyncTask(create_new_lexicon, { report: false })
 * if (await submit.run(name, description, url)) goto('/lexicons/me')
 * // markup: {#if submit.error}<p>{submit.error.message}</p>{/if}
 * ```
 *
 * @template {any[]} A - Arguments of the operation.
 * @template R - Result of the operation.
 */
export class AsyncTask {
    /** @type {boolean} True while the latest run is in progress. */
    pending = $state(false)
    /** @type {AppError | null} Error of the latest run, `null` if it succeeded or is in progress. */
    error = $state(null)
    /** @type {R | undefined} Result of the latest successful run (kept while a new run is in progress). */
    result = $state.raw()

    /** @type {AsyncAction<A, R>} */
    #action
    /** @type {boolean} */
    #report
    /** Number of the latest run, used to drop the outcome of older runs. */
    #last_run = 0

    /**
     * @param {AsyncAction<A, R>} action - Async operation, usually a service function.
     * @param {AsyncTaskOptions} [options]
     */
    constructor(action, { report = true } = {}) {
        this.#action = action
        this.#report = report
    }

    /**
     * Runs the operation.
     *
     * @param {A} args - Arguments given to the operation.
     * @returns {Promise<boolean>} True if the operation succeeded (and this run is still the latest one).
     */
    async run(...args) {
        const run = ++this.#last_run
        this.pending = true
        this.error = null
        try {
            const result = await this.#action(...args)
            if (run !== this.#last_run) return false
            this.result = result
            return true
        } catch (error) {
            if (run !== this.#last_run) return false
            if (this.#report) {
                this.error = report_error(error)
            } else {
                // Expected failures are shown by the component; only bugs are worth logging.
                if (!(error instanceof AppError)) console.error(error)
                this.error = AppError.from(error)
            }
            return false
        } finally {
            if (run === this.#last_run) this.pending = false
        }
    }

    /**
     * Forgets the error and the result (e.g. when a form is edited again).
     * A run in progress is dropped.
     */
    reset() {
        this.#last_run++
        this.pending = false
        this.error = null
        this.result = undefined
    }
}
