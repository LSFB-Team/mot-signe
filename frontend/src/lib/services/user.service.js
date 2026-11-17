import { send_request } from '$lib/services/api.service.js'
import { user as user_store } from '$lib/stores/user.js'
import { User } from '$lib/entities/user.js'

/**
 * API calls about the current user's account.
 * Every function throws an `AppError` (see `$lib/errors/app-error.js`) on failure.
 *
 * @module
 */

/**
 * Fetches the current user.
 *
 * @returns {Promise<User>}
 */
export async function get_user_data() {
    const user_data = await send_request({
        url: '/users/me',
        method: 'GET',
        authenticated: true,
    })
    return new User(user_data)
}

/**
 * Changes the password of the current user.
 * A 400 error means the old password is wrong, a 422 that the new one is ill-formatted.
 *
 * @param {{old_password: string, new_password: string}} params
 * @returns {Promise<User>}
 */
export async function update_user_password({ old_password, new_password }) {
    const user_data = await send_request({
        url: '/users/me/password',
        method: 'PATCH',
        body: {
            old_password: old_password.trim(),
            new_password: new_password.trim(),
        },
        authenticated: true,
        error_messages: {
            400: 'Le mot de passe est incorrect.',
            422: 'Le format du mot de passe est invalide.',
        },
    })
    return new User(user_data)
}

/**
 * Updates the names of the current user (empty names are removed), and the `user` store.
 *
 * @param {{firstname: string, lastname: string}} options
 * @returns {Promise<User>} The updated user.
 */
export async function update_user_info({ firstname, lastname }) {
    firstname = firstname.trim()
    lastname = lastname.trim()
    const user_data = await send_request({
        url: '/users/me',
        method: 'PATCH',
        body: {
            firstname: firstname.length > 0 ? firstname : null,
            lastname: lastname.length > 0 ? lastname : null,
        },
        authenticated: true,
        error_messages: { 422: 'Veuillez entrer des données valides !' },
    })
    const new_user = new User(user_data)
    user_store.set(new_user)
    return new_user
}

/**
 * Creates an account. A validation email is sent to the user.
 * Errors: 400 for an invalid or taken username, 406 for a taken email,
 * 422 with the invalid fields in `error.details` (`{loc: [string, string], ...}[]`).
 *
 * @param {string} username
 * @param {string} email
 * @param {string} firstname
 * @param {string} lastname
 * @param {string} password
 * @returns {Promise<User>}
 */
export async function create_new_user(username, email, firstname, lastname, password) {
    const user_data = await send_request({
        url: '/users/new',
        method: 'POST',
        body: { username, email, firstname, lastname, password },
        error_messages: {
            400: 'Ce nom d\'utilisateur est invalide ou déjà utilisé.',
            406: 'Cette adresse email est déjà utilisée par un autre compte.',
            422: 'Certains champs sont invalides.',
        },
    })
    return new User(user_data)
}
