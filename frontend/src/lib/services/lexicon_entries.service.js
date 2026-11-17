import { send_request } from '$lib/services/api.service.js'

/**
 * API calls about the sharing, approval and deletion of signs (lexicon entries).
 * Every function throws an `AppError` (see `$lib/errors/app-error.js`) on failure.
 *
 * @module
 */

/** Message of the 404 errors of this module. */
const NOT_FOUND_MESSAGE = 'Le signe ou le lexique n\'existe pas.'

/**
 * Shares a sign in a lexicon (it may have to be approved by an administrator).
 *
 * @param {string} entry_id - Id of the sign.
 * @param {string} lexicon_id
 * @returns {Promise<any>}
 */
export async function share_entry_in_lexicon(entry_id, lexicon_id) {
    return send_request({
        url: `/lexicon-entries/${entry_id}/share/${lexicon_id}`, method: 'POST', authenticated: true,
        error_messages: {
            403: 'Vous n\'avez pas les droits de partager ce signe dans ce lexique.',
            404: NOT_FOUND_MESSAGE,
        },
    })
}

/**
 * Removes a sign from a lexicon.
 *
 * @param {string} entry_id - Id of the sign.
 * @param {string} lexicon_id
 * @returns {Promise<any>}
 */
export async function unshare_entry_in_lexicon(entry_id, lexicon_id) {
    return send_request({
        url: `/lexicon-entries/${entry_id}/unshare/${lexicon_id}`, method: 'DELETE', authenticated: true,
        error_messages: {
            403: 'Vous n\'avez pas les droits de changer la visibilité de ce signe dans ce lexique.',
            404: NOT_FOUND_MESSAGE,
        },
    })
}

/**
 * Approves a sign waiting in a lexicon (administrators only).
 *
 * @param {string} entry_id - Id of the sign.
 * @param {string} lexicon_id
 * @returns {Promise<any>}
 */
export async function approve_entry_in_lexicon(entry_id, lexicon_id) {
    return send_request({
        url: `/lexicon-entries/${entry_id}/lexicons/${lexicon_id}/accept`, method: 'PATCH', authenticated: true,
        error_messages: {
            403: 'Vous n\'avez pas les droits d\'effectuer cette opération.',
            404: NOT_FOUND_MESSAGE,
        },
    })
}

/**
 * Rejects a sign waiting in a lexicon (administrators only).
 *
 * @param {string} entry_id - Id of the sign.
 * @param {string} lexicon_id
 * @returns {Promise<any>}
 */
export async function reject_entry_in_lexicon(entry_id, lexicon_id) {
    return send_request({
        url: `/lexicon-entries/${entry_id}/lexicons/${lexicon_id}/reject`, method: 'PATCH', authenticated: true,
        error_messages: {
            403: 'Vous n\'avez pas les droits d\'effectuer cette opération.',
            404: NOT_FOUND_MESSAGE,
        },
    })
}

/**
 * Deletes a sign.
 *
 * @param {string} entry_id - Id of the sign.
 * @returns {Promise<any>}
 */
export async function delete_lexicon_entry(entry_id) {
    return send_request({
        url: `/lexicon-entries/${entry_id}`, method: 'DELETE', authenticated: true,
        error_messages: {
            403: 'Vous n\'avez pas les droits de supprimer ce signe.',
            404: NOT_FOUND_MESSAGE,
        },
    })
}
