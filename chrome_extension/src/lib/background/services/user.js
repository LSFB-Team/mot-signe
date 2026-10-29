import {send_request} from './api.js'
import {User} from '../entities/user.js'

export async function fetch_user() {
    const user_data = await send_request({
        url: '/users/me',
        method: 'GET',
        authenticated: true,
    })
    return new User(user_data)
}
