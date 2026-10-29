import {get_local_storage} from './chrome.js'
import {HttpError} from '../exceptions/error_with_code.js'

const API_HOST = import.meta.env.VITE_BACKEND_URL

/**
 * Send a request to the API
 * @param {string} url
 * @param {Object | null} body
 * @param {'GET' | 'POST'} method
 * @param {boolean} authenticated
 * @param {Object | null} query
 * @param {FormData | null} form_data
 */
export async function send_request(
    {
        url = '/',
        body = null,
        method = 'POST',
        authenticated = false,
        query = null,
        form_data = null,
    }
) {
    const storage = get_local_storage()
    const {access_token} = await storage.get('access_token')
    const headers = {}
    let query_str = ""
    if (query) {
        query_str = '?' + new URLSearchParams(query).toString()
    }
    if (authenticated && !!access_token) {
        headers['Authorization'] = 'Bearer ' + access_token
    }
    if (body) {
        body = JSON.stringify(body)
        headers['Content-Type'] = 'application/json'
    } else if (form_data) {
        body = form_data
    }
    const response = await fetch(`${API_HOST}${url}${query_str}`, {method, headers, body})
    if (response.status !== 200) {
        throw new HttpError({
            message: response.statusText,
            status: response.status,
        })
    }
    return await response.json()
}