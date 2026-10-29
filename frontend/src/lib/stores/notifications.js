import {writable} from 'svelte/store'

/**
 * Represents a single notification message.
 * @typedef {object} NotificationMessage
 * @property {string} id - A unique identifier for the message.
 * @property {string} text - The content of the message.
 * @property {'info' | 'success' | 'warning' | 'danger'} type - The type of message (for styling).
 * @property {number} duration - How long the message should be visible in milliseconds.
 */

const DEFAULT_DURATION = 3000

/**
 * Creates the notification store using writable.
 * The store directly holds the array of messages.
 * @returns {import('svelte/store').Writable<NotificationMessage[]> & { add: typeof add_notification, remove: remove_notification }}
 */
function create_notification_store() {
    const {subscribe, update} = writable([])

    /**
     * Adds a new notification message to the store.
     * @param {string} text - The message text.
     * @param {'info' | 'success' | 'warning' | 'danger'} [type='info'] - The message type.
     * @param {number} [duration=DEFAULT_DURATION] - Visibility duration in milliseconds.
     */
    function add_notification(text, type = 'info', duration = DEFAULT_DURATION) {
        const id = crypto.randomUUID() // Generate a unique ID
        /** @type {NotificationMessage} */
        const new_message = {id, text, type, duration}

        update((current_messages) => {
            return [...current_messages, new_message]
        })

        setTimeout(() => {
            remove_notification(id)
        }, duration)
    }

    /**
     * Removes a notification message from the store by its ID.
     * @param {string} id - The ID of the message to remove.
     */
    function remove_notification(id) {
        update((currentMessages) => {
            return currentMessages.filter((msg) => msg.id !== id)
        })
    }

    return {
        subscribe,
        add: add_notification,
        remove: remove_notification,
    }
}

export const notifications = create_notification_store()