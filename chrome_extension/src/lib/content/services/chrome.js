import {Message} from '../../shared/message.js'

/**
 * Send a message to the background script
 * @param {string} name
 * @param {object} data
 * @return {Promise<Message>}
 */
export async function send_message(
    name,
    data = {},
) {
    return await chrome.runtime.sendMessage(new Message({name, data}))
}

export function on_message(name, callback) {
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
        if (message.name === name) {
            (async () => {
                const callback_message = await callback(message)
                let response_message = new Message({})
                if (callback_message) {
                    response_message = callback_message
                    if (response_message.status !== 0) {
                        // current_alert.set("Une erreur est survenue !")  // TODO: update the message depending on the error
                    }
                }
                sendResponse(response_message)
            })();
        }
        // Indicate that the response will be sent asynchronously
        return true
    })
}