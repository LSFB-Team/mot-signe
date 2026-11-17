import { send_request } from '$lib/services/api.service.js'

/**
 * API calls about the members of a lexicon (administrators only).
 * Every function throws an `AppError` (see `$lib/errors/app-error.js`) on failure.
 *
 * @module
 */

/** Messages of the errors of this module, by HTTP status. */
const ERROR_MESSAGES = {
    400: 'Cette opération n\'est pas possible sur ce membre.',
    403: 'Vous n\'avez pas les droits de gérer les membres de ce lexique.',
    404: 'Le membre ou le lexique n\'existe pas.',
}

/**
 * Removes a member from a lexicon (or rejects a membership request).
 *
 * @param {string} lexicon_id
 * @param {string} removed_member_id - Id of the user removed from the lexicon.
 * @returns {Promise<any>}
 */
export async function remove_member_from_lexicon(lexicon_id, removed_member_id) {
    return send_request({
        url: `/lexicons/${lexicon_id}/members/${removed_member_id}`, method: 'DELETE', authenticated: true,
        error_messages: ERROR_MESSAGES,
    })
}

/**
 * Updates the status of a member (approval of the membership, administration rights).
 *
 * @param {string} lexicon_id
 * @param {string} member_id - Id of the user.
 * @param {boolean} is_approved - If true, the user is a member (not only a candidate).
 * @param {boolean} is_admin - If true, the user administers the lexicon.
 * @returns {Promise<any>}
 */
export async function update_member_status(lexicon_id, member_id, is_approved, is_admin) {
    return send_request({
        url: `/lexicons/${lexicon_id}/members/${member_id}/status`,
        method: 'PATCH',
        body: { is_approved, is_admin },
        authenticated: true,
        error_messages: ERROR_MESSAGES,
    })
}
