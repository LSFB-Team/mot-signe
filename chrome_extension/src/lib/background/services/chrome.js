import {Message} from '../../shared/message.js'

export async function send_message(tab_id, name, data = {}) {
    await chrome.tabs.sendMessage(tab_id, new Message({name, data})).then()
}


export function on_message(name, callback) {
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
        if (message.name === name) {
            (async () => {
                const callback_response = await callback(message)
                let response_message = new Message({})
                if (callback_response) {
                    response_message = callback_response
                }
                sendResponse(response_message)
            })();
        }
        // Indicates that the response will be sent asynchronously
        return true
    })
}

export async function broadcast_message(name, data) {
    const tabs = await chrome.tabs.query({})
    for (let tab of tabs) {
        try {
            await send_message(tab.id, name, data)
        } catch (err) {
            // It often happens that we cannot send a message to a tab.
            // It could be a special tab or an inactive one for example.
            // We ignore this case to avoid spamming the console.
        }
    }
}

export function add_context_menu(id, text) {
    chrome.runtime.onInstalled.addListener(() => {
        chrome.contextMenus.create({
            id: id,
            title: text,
            contexts: ['selection'],
        })
    })
}

export function update_context_menu(id, text) {
    chrome.contextMenus.update(id, {
        title: text,
        contexts: ["selection"],
    })
}


/**
 * Call a function when the user interact with a given context menu element.
 * @param {string} tab_id - id of the context menu element.
 * @param {function} callback - callback
 */
export function on_context_menu(tab_id, callback) {
    chrome.contextMenus.onClicked.addListener(async (info, tab) => {
        if (info.menuItemId !== tab_id) {
            return
        }
        if (tab.id < 0) {
            const tabs = await chrome.tabs.query({active: true, currentWindow: true})
            if (tabs.length < 1) {
                throw Error('Unable to fetch the active tab.')
            }
            tab = tabs[0]
        }
        await callback(tab)
    })
}

export function on_startup(callback) {
    chrome.runtime.onStartup.addListener(callback)
    chrome.runtime.onInstalled.addListener(callback)
}

export function get_local_storage() {
    return chrome.storage.local
}