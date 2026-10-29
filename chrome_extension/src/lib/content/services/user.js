import {send_message} from './chrome.js'
import {STATUS} from '../../shared/status_codes.js'
import {current_user} from '../stores/user.js'

export async function login({username_or_email, password}) {
    const response = await send_message('user-login', {username_or_email, password})
    // TODO: error messages here
    if (response.status === STATUS.ok) {
        console.log('[MOSI] User manually logged in.')
        current_user.set(response.data)
    }
}

export async function logout() {
    await send_message('user-logout')
}

export async function try_auto_login() {
    const response = await send_message('is-user-logged-in')
    if (response.status === STATUS.ok) {
        console.log('[MOSI] User auto-logged in.')
        current_user.set(response.data)
    }
}
