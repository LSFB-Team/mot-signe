import { ServerNotRespondingError } from '$lib/errors/server-not-responding.js'
import { HttpError } from '$lib/errors/http-error.js'
import { InternalServerError } from '$lib/errors/internal-server-error.js'
import { error as error_store } from '$lib/stores/error.js'
import { PUBLIC_API_HOST } from '$env/static/public'

export const API_HOST = PUBLIC_API_HOST;

/**
 * Send a request to the API
 * @param {string} url
 * @param {Object | null} body
 * @param {FormData | null} form_data
 * @param {'GET' | 'POST'} method
 * @param {boolean} authenticated
 * @param {Object | URLSearchParams | null} query
 * @param {string | null} download_file
 *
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
    },
) {
    const access_token = localStorage.getItem('access_token')
    const headers = {}
    if (body) {
        headers['Content-Type'] = 'application/json'
        body = JSON.stringify(body)
    } else if (form_data) {
        // The Content-Type is automatically set by the browser if we have a form-data.
        body = form_data
    }

    if (query) {
        if (!(query instanceof URLSearchParams)) {
            query = new URLSearchParams(query)
        }
        url += '?' + query.toString()
    }

    if (authenticated && !!access_token) {
        headers['Authorization'] = 'Bearer ' + access_token
    }
    let response
    try {
        response = await fetch(
            `${PUBLIC_API_HOST}${url}`,
            { method, headers, body },
        )
    } catch {
        const error = new ServerNotRespondingError()
        error_store.set(error)
        throw error
    }
    if (response.status === 500) {
        const error = new InternalServerError()
        error_store.set(error)
        throw error
    }
    if (response.status !== 200) {
        let error_message = await response.json()
        throw new HttpError(error_message.detail, response.status)
    }
    if (download_file) {
        const blob = await response.blob()
        const tmp_link = document.createElement('a')
        tmp_link.href = URL.createObjectURL(blob)
        tmp_link.download = download_file
        document.body.appendChild(tmp_link)
        tmp_link.click()
        tmp_link.remove()
        return
    }

    return await response.json()
}
