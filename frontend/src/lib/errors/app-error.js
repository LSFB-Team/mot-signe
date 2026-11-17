/**
 * Errors of the application.
 *
 * Every failure reaching a component is an `AppError` whose `message` is in French and safe to show
 * to the user. Components that need to react differently to some failures check the class
 * (`instanceof NetworkError`) or the HTTP `status` (`error.status === 404`).
 *
 * @module
 */

/** Message used when nothing more precise is known about a failure. */
export const UNKNOWN_ERROR_MESSAGE = 'Une erreur inconnue est survenue.'

/**
 * Default messages of the API errors, by HTTP status.
 * Services override them per endpoint with the `error_messages` option of `send_request`.
 *
 * @type {Readonly<Record<number, string>>}
 */
export const DEFAULT_ERROR_MESSAGES = Object.freeze({
    400: 'La requête est invalide.',
    401: 'Vous devez être connecté pour effectuer cette action.',
    403: 'Vous n\'avez pas les droits nécessaires pour effectuer cette action.',
    404: 'L\'élément demandé n\'existe pas.',
    413: 'Le fichier envoyé est trop volumineux.',
    422: 'Les données fournies sont invalides.',
    500: 'Une erreur interne au serveur est survenue. Réessayez plus tard.',
})

/**
 * @typedef {Object} AppErrorOptions
 * @property {number | null} [status=null] - HTTP status of the response, if the error comes from the API.
 * @property {unknown} [details=null] - Raw details sent by the API (e.g. the list of invalid fields of a 422).
 * @property {unknown} [cause] - Original error (kept for debugging).
 */

/**
 * Base class of the errors of the application: its message can be displayed as is.
 */
export class AppError extends Error {
    /** @type {number | null} HTTP status of the response, `null` when the error doesn't come from the API. */
    status
    /** @type {unknown} Raw details sent by the API. */
    details

    /**
     * @param {string} [message] - Message for the user, in French.
     * @param {AppErrorOptions} [options]
     */
    constructor(message = UNKNOWN_ERROR_MESSAGE, { status = null, details = null, cause } = {}) {
        super(message, { cause })
        this.name = new.target.name
        this.status = status
        this.details = details
    }

    /**
     * Converts any thrown value to an `AppError`, so that its message is always safe to display.
     *
     * @param {unknown} error - Caught value.
     * @returns {AppError} The error itself if it is already an `AppError`, else a generic one wrapping it.
     */
    static from(error) {
        return error instanceof AppError ? error : new AppError(UNKNOWN_ERROR_MESSAGE, { cause: error })
    }
}

/**
 * The server could not be reached (offline, DNS failure, server down, CORS...).
 */
export class NetworkError extends AppError {
    /**
     * @param {unknown} [cause] - Error thrown by `fetch`.
     */
    constructor(cause) {
        const offline = typeof navigator !== 'undefined' && !navigator.onLine
        super(
            offline
                ? 'Vous êtes hors ligne. Vérifiez votre connexion internet.'
                : 'Impossible de contacter le serveur. Réessayez plus tard.',
            { cause },
        )
    }
}

/**
 * The API answered with an error status (4xx or 5xx).
 */
export class ApiError extends AppError {
    /** @type {number} HTTP status of the response. */
    status

    /**
     * @param {string} message - Message for the user, in French.
     * @param {number} status - HTTP status of the response.
     * @param {unknown} [details] - `detail` field of the response body (FastAPI).
     */
    constructor(message, status, details = null) {
        super(message, { status, details })
        this.status = status
    }

    /**
     * Factory building the error of a failed response.
     * The message is the endpoint-specific one if given, else the default one for the status.
     *
     * @param {Response} response - Response whose status is not ok.
     * @param {Record<number, string>} [messages={}] - Messages of the endpoint, by HTTP status.
     * @returns {Promise<ApiError>}
     */
    static async from_response(response, messages = {}) {
        const { status } = response
        const message = messages[status]
            ?? DEFAULT_ERROR_MESSAGES[status]
            ?? (status >= 500 ? DEFAULT_ERROR_MESSAGES[500] : UNKNOWN_ERROR_MESSAGE)
        return new ApiError(message, status, await read_error_details(response))
    }
}

/**
 * Reads the `detail` field of an error response (FastAPI), without failing on a non-JSON body.
 *
 * @param {Response} response
 * @returns {Promise<unknown>} The details, or `null` if the body has none.
 */
async function read_error_details(response) {
    try {
        const body = await response.json()
        return body?.detail ?? null
    } catch {
        return null
    }
}
