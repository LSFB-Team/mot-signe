import {send_message, on_message, add_context_menu, update_context_menu, on_context_menu, on_startup, broadcast_message} from './lib/background/services/chrome.js'
import {attempt_auto_login, login, logout} from './lib/background/services/authentication.js'
import {current_user} from './lib/background/stores/user.js'
import {STATUS} from './lib/shared/status_codes.js'
import {get} from 'svelte/store'
import {Message} from './lib/shared/message.js'
import {get_word_translations, upload_new_translation} from './lib/background/services/translation.js'
import {get_user_lexicons} from './lib/background/services/lexicons.js'
import {data_url_to_blob} from './lib/shared/files.js'

add_context_menu('translate-selected-word', 'Traduire en LSFB')
on_context_menu('translate-selected-word', async (tab) => {
    await send_message(tab.id, 'ask-selection-translation')
})

on_message('user-login', async (message) => {
    const {username_or_email, password} = message.data
    const login_message = await login({username_or_email, password})
    if (login_message.status === STATUS.ok) {
        console.log('Successfully logged in.')
    } else {
        console.log(login_message.text)
    }
    return login_message
})

on_message('user-logout', async () => {
    logout()
})

on_message('is-user-logged-in', async (message) => {
    const user = get(current_user)
    if (user) {
        return new Message({status_code: STATUS.ok, data: user})
    } else {
        return new Message({status_code: STATUS.empty})
    }
})

on_message('translate-word', async (message) => {
    try {
        const translations = await get_word_translations(message.data.word)
        return new Message({status_code: STATUS.ok, data: {translations}})
    } catch (err) {
        return new Message({
            text: "Failed to translate the word.",
            status_code: STATUS.server_error, // TODO: send good status etc
        })
    }
})

on_message('fetch-lexicons', async(message) => {
    try {
        const lexicons = await get_user_lexicons()
        return new Message({status_code: STATUS.ok, data: {lexicons}})
    } catch (err) {
        return new Message({
            text: "Failed to fetch user lexicons.",
            status_code: STATUS.server_error, // TODO: send good status etc
        })
    }
})

on_message('upload-new-translation', async (message) => {
    try {
        await upload_new_translation(message.data)
        return new Message({status_code: STATUS.ok})
    } catch (err) {
        return new Message({
            text: "Failed to upload new translation.",
            status_code: STATUS.server_error, // TODO: send good status etc
        })
    }
})

on_startup(attempt_auto_login)

current_user.subscribe(async (user) => {
    await broadcast_message("user_logged_in", user)
})
