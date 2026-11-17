import { ApiError, NetworkError } from '$lib/errors/app-error.js'
import { user as user_store } from '$lib/stores/user.js'
import { PUBLIC_API_HOST } from '$app/env/public'

export const API_HOST = PUBLIC_API_HOST

/** Message of the 401 error received when the stored access token is no longer valid. */
const SESSION_EXPIRED_MESSAGE = 'Votre session a expiré, veuillez vous reconnecter.'

/**
 * @typedef {Object} RequestOptions
 * @property {string} [url='/'] - Path of the endpoint, appended to `PUBLIC_API_HOST`.
 * @property {Object | null} [body=null] - JSON body.
 * @property {FormData | null} [form_data=null] - Multipart body (used if there is no `body`).
 * @property {'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE'} [method='POST'] - HTTP method.
 * @property {boolean} [authenticated=false] - If true, the stored access token is sent.
 * @property {Record<string, string> | URLSearchParams | null} [query=null] - Query string parameters.
 * @property {string | null} [download_file=null] - If set, the response is saved by the browser under this file name.
 * @property {Record<number, string>} [error_messages={}] - French messages of the endpoint's errors, by HTTP status.
 * Statuses without a message get the default one (see `DEFAULT_ERROR_MESSAGES`).
 */

/**
 * Sends a request to the API.
 *
 * Every failure is thrown as an `AppError` whose message can be shown to the user:
 * `NetworkError` when the server can't be reached, `ApiError` when it answers with an error status.
 * A 401 on an authenticated request means the session has expired: the user is signed out.
 *
 * @param {RequestOptions} options
 * @returns {Promise<any>} The parsed JSON body, or `null` if the response has no body or is downloaded.
 * @throws {import('$lib/errors/app-error.js').AppError}
 */
export async function send_request(
    {
        url = '/',
        body = null,
        form_data = null,
        method = 'POST',
        authenticated = false,
        query = null,
        download_file = null,
        error_messages = {},
    },
) {
    const access_token = authenticated ? localStorage.getItem('access_token') : null
    /** @type {Record<string, string>} */
    const headers = {}
    /** @type {BodyInit | null} */
    let request_body = null
    if (body) {
        headers['Content-Type'] = 'application/json'
        request_body = JSON.stringify(body)
    } else if (form_data) {
        // The Content-Type is automatically set by the browser if we have a form-data.
        request_body = form_data
    }

    if (query) {
        const search_params = query instanceof URLSearchParams ? query : new URLSearchParams(query)
        url += '?' + search_params.toString()
    }

    if (access_token) {
        headers['Authorization'] = 'Bearer ' + access_token
    }

    let response
    try {
        response = await fetch(`${PUBLIC_API_HOST}${url}`, { method, headers, body: request_body })
    } catch (error) {
        throw new NetworkError(error)
    }

    if (!response.ok) {
        if (response.status === 401 && access_token) {
            end_expired_session()
            throw await ApiError.from_response(response, { 401: SESSION_EXPIRED_MESSAGE })
        }
        throw await ApiError.from_response(response, error_messages)
    }

    if (download_file) {
        save_file(await response.blob(), download_file)
        return null
    }

    const text = await response.text()
    return text ? JSON.parse(text) : null
}

/**
 * Forgets the expired access token and the current user.
 * (Same as `sign_out` of `login.service.js`, which can't be imported here: it imports this module.)
 */
function end_expired_session() {
    localStorage.removeItem('access_token')
    user_store.set(null)
}

/**
 * Makes the browser save a file.
 *
 * @param {Blob} blob - Content of the file.
 * @param {string} file_name - Name proposed to the user.
 */
function save_file(blob, file_name) {
    const object_url = URL.createObjectURL(blob)
    const tmp_link = document.createElement('a')
    tmp_link.href = object_url
    tmp_link.download = file_name
    document.body.appendChild(tmp_link)
    tmp_link.click()
    tmp_link.remove()
    // The download has started: the blob can be released once the click is handled.
    setTimeout(() => URL.revokeObjectURL(object_url))
}
