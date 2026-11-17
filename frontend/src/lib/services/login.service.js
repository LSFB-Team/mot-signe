import { send_request } from '$lib/services/api.service.js'
import { tried_auto_login, user as user_store } from '$lib/stores/user.js'
import { get_user_data } from '$lib/services/user.service.js'
import { ApiError } from '$lib/errors/app-error.js'

/**
 * Authentication: sign in / out, email validation and password reset.
 * Every function throws an `AppError` (see `$lib/errors/app-error.js`) on failure.
 *
 * @module
 */

/**
 * Signs the user in: stores the access token and the user.
 *
 * @param {{username_or_email: string, password: string}} credentials
 * @returns {Promise<any>} The token data sent by the API.
 */
export async function sign_in({ username_or_email, password }) {
    const data = await send_request({
        url: '/auth/generate/access_token',
        body: { username_or_email, password },
        error_messages: { 401: 'Le nom d\'utilisateur ou le mot de passe est incorrect.' },
    })
    localStorage.setItem('access_token', data['access_token'])
    user_store.set(await get_user_data())
    return data
}

/**
 * Signs the user out.
 */
export function sign_out() {
    localStorage.removeItem('access_token')
    user_store.set(null)
}

/**
 * Signs the user in with the stored access token, if any. Sets `tried_auto_login` once done.
 * The token is only dropped when the API rejects it: a server outage doesn't sign the user out.
 */
export async function try_auto_login() {
    if (localStorage.getItem('access_token') === null) {
        tried_auto_login.set(true)
        return
    }
    try {
        user_store.set(await get_user_data())
    } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
            sign_out()
        } else {
            console.error('Automatic sign in failed:', error)
        }
    }
    tried_auto_login.set(true)
}

/**
 * Sends again the email validating an account.
 *
 * @param {string} email
 * @returns {Promise<any>}
 */
export async function send_validation_email(email) {
    return send_request({
        url: `/users/validate_email/send`,
        method: 'POST',
        body: { email },
        error_messages: {
            400: 'Votre compte est déjà validé.',
            404: 'Aucun compte n\'est associé à cette adresse e-mail. Inscrivez vous !',
        },
    })
}

/**
 * Validates an account with the token of the validation email.
 *
 * @param {string} token
 * @returns {Promise<any>}
 */
export async function validate_email(token) {
    return send_request({
        url: `/users/validate_email`,
        body: { token },
        method: 'POST',
        error_messages: { 401: 'Le lien de validation est invalide ou a expiré.' },
    })
}

/**
 * Sends an email to reset the password of an account.
 *
 * @param {string} email
 * @returns {Promise<any>}
 */
export async function send_reset_password_email(email) {
    return send_request({
        url: `/users/reset_password/send`, body: { email }, method: 'POST',
        error_messages: {
            404: 'Votre compte n\'existe pas ou l\'email est invalide.',
            422: 'L\'adresse email est invalide.',
        },
    })
}

/**
 * Resets the password of an account with the token of the reset email.
 *
 * @param {string} token
 * @param {string} password - New password.
 * @returns {Promise<any>}
 */
export async function reset_user_password(token, password) {
    return send_request({
        url: `/users/reset_password`, body: { token, password }, method: 'POST',
        error_messages: {
            401: 'Le code de réinitialisation est invalide ou a expiré.',
            404: 'L\'utilisateur n\'existe pas.',
            422: 'Le format du mot de passe est invalide.',
        },
    })
}
