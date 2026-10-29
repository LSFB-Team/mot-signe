import { send_request } from '$lib/services/api.service.js'
import { tried_auto_login, user as user_store } from '$lib/stores/user.js'
import { get_user_data } from '$lib/services/user.service.js'
import { UserWrongCredentialsError } from '$lib/errors/user-wrong-credentials.js'
import { InvalidDataError } from '$lib/errors/invalid-data.js'
import { HttpError } from '$lib/errors/http-error.js'
import { NotFoundError } from '$lib/errors/not-found.js'
import { error as error_store } from '$lib/stores/error.js'
import { User } from '$lib/entities/user.js'
import { InternalServerError } from '$lib/errors/internal-server-error.js'


export async function sign_in({ username_or_email, password }) {
    let data
    try {
        data = await send_request({
            url: '/auth/generate/access_token',
            body: { username_or_email, password },
        })
    } catch (error) {
        if (error instanceof HttpError) {
            if (error.status === 401) {
                error = new UserWrongCredentialsError()
                error_store.set(error)
            }
        }
        throw error
    }
    const token = data['access_token']
    localStorage.setItem('access_token', token)
    const user = await get_user_data()
    user_store.set(user)
    return data
}

export async function sign_out() {
    localStorage.removeItem('access_token')
    user_store.set(null)
}


export async function try_auto_login() {
    if (localStorage.getItem('access_token') === null) {
        tried_auto_login.set(true)
        return
    }
    try {
        const user_data = await get_user_data()
        user_store.set(new User(user_data))
        console.log('User automatically logged in.')
    } catch {
        await sign_out()
    }
    tried_auto_login.set(true)
}

export async function send_validation_email(email) {
    let data
    try {
        data = await send_request({
            url: `/users/validate_email/send`,
            method: 'POST',
            body: { email },
        })
    } catch (error) {
        if (error instanceof HttpError) {
            let error_details
            if (error.status === 404) {
                error_details = new UserWrongCredentialsError('Aucun compte n\'est associé à cette adresse e-mail. Inscrivez vous !')
            } else if (error.status === 400) {
                error_details = new InvalidDataError('Votre compte est déjà validé.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function validate_email(token) {
    let data
    try {
        data = await send_request({
            url: `/users/validate_email`,
            body: { token },
            method: 'POST',
        })
    } catch (error) {
        if (error instanceof HttpError) {
            if (error.status === 401) {
                error = new InvalidDataError()
                error_store.set(error)
            }
        }
        throw error
    }
    return data
}
/**
 * @param {String} email 
 */
export async function send_reset_password_email(email) {
    let data
    try {
        data = await send_request({
            url: `/users/reset_password/send`, body: { email }, method: 'POST',
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('L\'utilisateur n\'existe pas.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

/**
 * @param {String} token 
 * @param {String} password 
 */
export async function reset_user_password(token, password) {
    let data
    try {
        data = await send_request({
            url: `/users/reset_password`, body: { token, password }, method: 'POST',
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('L\'utilisateur n\'existe pas.')
            } else if (status === 401) {
                error_details = new InvalidDataError('Le token est invalide ou a expiré.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}