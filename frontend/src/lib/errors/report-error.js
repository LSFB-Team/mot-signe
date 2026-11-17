import { AppError } from '$lib/errors/app-error.js'
import { notifications } from '$lib/stores/notifications.js'

/**
 * Reports an error to the user (danger notification) and to the developer (console).
 * Use it for failures of actions that have no place to show an inline message.
 *
 * @param {unknown} error - Caught value: its message is shown only if it is an `AppError`.
 * @returns {AppError} The reported error, as an `AppError`.
 */
export function report_error(error) {
    const app_error = AppError.from(error)
    console.error(app_error.cause ?? app_error)
    notifications.add(app_error.message, 'danger')
    return app_error
}
