import {get_selected_word_if_any} from './lib/content/services/selection.js'
import {send_message, on_message} from './lib/content/services/chrome.js'
import {create_application_in_content} from './lib/content/services/modal.js'
import {selected_word as selected_word_store} from './lib/content/stores/word.js'
import {current_user} from './lib/content/stores/user.js'


on_message('ask-selection-translation', () => {
    const selected_word = get_selected_word_if_any()
    if (!selected_word) {
        console.log("[MOSI] Cannot translate current selection.")
        return
    }
    console.log("[MOSI] Translated word: " + selected_word)
    selected_word_store.set(selected_word)
    create_application_in_content()
})

on_message('user_logged_in', (message) => {
    console.log("[MOSI] User logged in.")
    current_user.set(message.data)
})
