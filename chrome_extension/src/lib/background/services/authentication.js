import {get_local_storage} from './chrome.js'
import {send_request} from './api.js'
import {current_user} from '../stores/user.js'
import {fetch_user} from './user.js'
import {Message} from '../../shared/message.js'
import {STATUS} from '../../shared/status_codes.js'
import {HttpError} from '../exceptions/error_with_code.js'


async function is_token_expired(token) {
    try {
        const payload = JSON.parse(atob(token.split('.')[1]))
        const expirationTime = payload.exp * 1000 // Convert to milliseconds
        return Date.now() >= expirationTime
    } catch (error) {
        console.log('[MOSI] Unable to parse the token.')
        const storage = get_local_storage()
        await storage.remove('access_token')
        return false
    }
}


export async function attempt_auto_login() {
    console.log('[MOSI] Attempting to log in...')
    const storage = get_local_storage()
    const {access_token} = await storage.get('access_token')
    if (!access_token) {
        console.log('[MOSI] No access token. Auto login aborted.')
        current_user.set(null)
        return new Message({text: "No access token. Auto login aborted.", status_code: STATUS.ok})
    }
    if (await is_token_expired(access_token)) {
        console.log('[MOSI] Access token expired. Auto login aborted.')
        await storage.remove('access_token')
        current_user.set(null)
        return new Message({text: "Access token expired.", status_code: STATUS.token_expired})
    }
    try {
        const user = await fetch_user()
        current_user.set(user)
        console.log('[MOSI] Auto logged: ' + user.username)
        return new Message({text: "Auto logged-in.", status_code: STATUS.ok})
    } catch (err) {
        console.log('[MOSI] Failed to fetch user data. Auto login aborted.')
        console.log(err)
        current_user.set(null)
        return new Message({text: "Auto logged-in.", status_code: STATUS.ok})
    }
}


export async function login({username_or_email, password}) {
    try {
        const {access_token} = await send_request({
            url: '/auth/generate/access_token',
            method: 'POST',
            body: {username_or_email, password},
        })
        const storage = get_local_storage()
        await storage.set({'access_token': access_token})
    } catch (err) {
        if (!(err instanceof HttpError)) {
            console.log('API not responding.')
            current_user.set(null)
            return new Message({
                text: "Failed to login. Wrong credentials.",
                status_code: STATUS.server_not_responding,
            })
        }
        console.log('Failed to login. Wrong credentials.')
        current_user.set(null)
        return new Message({
            text: "Failed to login. Wrong credentials.",
            status_code: STATUS.wrong_credentials,
        })
    }
    try {
        const user = await fetch_user()
        current_user.set(user)
        return new Message({text: "User successfully logged in.", status_code: STATUS.ok})
    } catch (err) {
        console.log('Failed to login. Unable to fetch user data.')
        current_user.set(null)
        return new Message({
            text: "Failed to login. Unable to fetch user data.",
            status_code: STATUS.server_error
        })
    }
}

export function logout() {
    console.log('User logged-out.')
    current_user.set(null)
}

