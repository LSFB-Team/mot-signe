import { writable } from 'svelte/store'

/**
 * @typedef {'info' | 'success' | 'warning' | 'danger'} NotificationType
 */

/**
 * Represents a single notification message.
 * @typedef {object} NotificationMessage
 * @property {string} id - A unique identifier for the message.
 * @property {string} text - The content of the message.
 * @property {NotificationType} type - The type of message (for styling).
 * @property {number | null} duration - How long the message is visible in milliseconds (`null`: until removed).
 */

/** Visibility duration of the notifications, by default. */
const DEFAULT_DURATION = 3000
/** Errors stay a bit longer: the user must have time to read them. */
const DANGER_DURATION = 6000

/**
 * Creates the notification store using writable.
 * The store directly holds the array of messages.
 */
function create_notification_store() {
    /** @type {import('svelte/store').Writable<NotificationMessage[]>} */
    const { subscribe, update } = writable([])

    /**
     * Adds a new notification message to the store.
     *
     * @param {string} text - The message text.
     * @param {NotificationType} [type='info'] - The message type.
     * @param {number | null} [duration] - Visibility duration in milliseconds; `null` keeps the message
     * until `remove` is called (e.g. while a long task is running). Defaults to 3 s (6 s for `danger`).
     * @returns {string} The id of the message, to remove it earlier.
     */
    function add_notification(text, type = 'info', duration = type === 'danger' ? DANGER_DURATION : DEFAULT_DURATION) {
        const id = crypto.randomUUID()
        /** @type {NotificationMessage} */
        const new_message = { id, text, type, duration }

        update((current_messages) => [...current_messages, new_message])

        if (duration !== null) {
            setTimeout(() => remove_notification(id), duration)
        }
        return id
    }

    /**
     * Removes a notification message from the store by its ID.
     *
     * @param {string} id - The ID of the message to remove.
     */
    function remove_notification(id) {
        update((current_messages) => current_messages.filter((msg) => msg.id !== id))
    }

    return {
        subscribe,
        add: add_notification,
        remove: remove_notification,
    }
}

export const notifications = create_notification_store()
