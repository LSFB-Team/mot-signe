import {send_request} from './api.js'


export async function get_user_lexicons() {
    const data = await send_request({
        url: "/lexicons/me",
        method: 'GET',
        authenticated: true,
    })
    // todo error handling
    return data
}
