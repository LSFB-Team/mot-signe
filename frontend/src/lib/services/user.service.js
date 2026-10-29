import { send_request } from '$lib/services/api.service.js'
import { user as user_store } from '$lib/stores/user.js'
import { User } from '$lib/entities/user.js'
import { HttpError } from '$lib/errors/http-error.js'
import { error as error_store } from '$lib/stores/error.js'
import { InvalidDataError } from '$lib/errors/invalid-data.js'
import { InternalServerError } from '$lib/errors/internal-server-error.js'
import { UserWrongCredentialsError } from '$lib/errors/user-wrong-credentials.js'

export async function get_user_data() {
    const user_data = await send_request({
        url: '/users/me',
        method: 'GET',
        authenticated: true,
    })
    return new User(user_data)
}

/**
 * @param {{old_password: string, new_password: string}} params
 **/
export async function update_user_password({ old_password, new_password }) {
    let user_data
    try {
        user_data = await send_request({
            url: '/users/me/password',
            method: 'PATCH',
            body: {
                old_password: old_password.trim(),
                new_password: new_password.trim(),
            },
            authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 422) {
                error_details = new InvalidDataError("Le format du mot de passe est invalide.")
            } else if (status === 400) {
                error_details = new UserWrongCredentialsError("Le mot de passe est incorrect.")
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        } else {
            error_store.set(error)
        }
    }
    return new User(user_data)
}

/**
 * @param {{firstname?: string, lastname?: string}} options
 **/
export async function update_user_info({ firstname, lastname }) {
    firstname = firstname.trim()
    lastname = lastname.trim()
    let user_data
    try {
        user_data = await send_request({
            url: '/users/me',
            method: 'PATCH',
            body: {
                firstname: firstname.length > 0 ? firstname : null,
                lastname: lastname.length > 0 ? lastname : null,
            },
            authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 422) {
                error_details = new InvalidDataError()
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        } else {
            error_store.set(error)
        }
    }
    const new_user = new User(user_data)
    user_store.set(new_user)
    return new_user
}


/**
 * @param {string} username
 * @param {string} email
 * @param {string} firstname
 * @param {string} lastname
 * @param {string} password
 **/
export async function create_new_user(username, email, firstname, lastname, password) {
    let user_data

    user_data = await send_request({
        url: '/users/new',
        method: 'POST',
        body: { username, email, firstname, lastname, password },
        authenticated: true,
    })

    return new User(user_data)
}

