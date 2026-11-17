import { Lexicon, LexiconMembership } from '$lib/entities/lexicon.js'
import { LexiconEntry } from '$lib/entities/lexicon-entry.js'
import { API_HOST, send_request } from '$lib/services/api.service.js'

/**
 * API calls about lexicons and their signs (lexicon entries).
 * Every function throws an `AppError` (see `$lib/errors/app-error.js`) on failure.
 *
 * @module
 */

/** Message of the 403 errors of the lexicon settings. */
const CANNOT_EDIT_MESSAGE = 'Vous ne pouvez pas éditer ces informations.'

/**
 * Converts a lexicon entry sent by the API to a `LexiconEntry`.
 *
 * @param {any} lexicon_entry_data - Lexicon entry, as sent by the API.
 * @returns {LexiconEntry}
 */
export function parse_lexicon_entry(lexicon_entry_data) {
    const {
        id, words, lexicons, video_filename, mime_type, created_at, editable = false, approvable = false, author = null,
    } = lexicon_entry_data
    return new LexiconEntry({
        id,
        url: `${API_HOST}/static/videos/${video_filename}`,
        mime_type,
        words: words.map(/** @param {{id: string, word: string}} word */ ({ id, word }) => ({ id, word })),
        lexicons: lexicons,
        created_at: new Date(created_at),
        editable,
        approvable,
        author_id: author ? author.id : null,
    })
}

/**
 * Converts a lexicon membership sent by the API to a `LexiconMembership`.
 *
 * @param {any} lexicon_membership_data - Membership of the current user, as sent by the API.
 * @returns {LexiconMembership}
 */
export function parse_lexicon_membership(lexicon_membership_data) {
    const {
        is_admin, is_approved, lexicon, nb_members, nb_pending_members, nb_entries, nb_pending_entries,
    } = lexicon_membership_data
    return new LexiconMembership({
        is_admin: is_admin,
        is_approved: is_approved,
        lexicon: new Lexicon(lexicon),
        nb_members: nb_members,
        nb_pending_members: nb_pending_members,
        nb_entries: nb_entries,
        nb_pending_entries: nb_pending_entries,
    })
}

/**
 * @typedef {Object} SearchCriteria
 * @property {string} search - Searched text.
 * @property {number} page - Page of results (starting at 1).
 * @property {string} sorting - Sorting criterion (`relevance`, ...).
 * @property {string[]} [lexicon_ids] - Lexicons to search in (all of them if empty).
 * @property {boolean} [own_only=false] - If true, only the signs of the current user are searched.
 * @property {string} [sign_status='validated'] - Status of the searched signs.
 */

/**
 * @typedef {Object} SearchResult
 * @property {LexiconEntry[]} entries - Signs of the requested page.
 * @property {number} total_pages - Number of pages of results.
 */

/**
 * Searches the signs.
 *
 * @param {SearchCriteria} criteria
 * @returns {Promise<SearchResult>}
 */
export async function search_lexicon_entries({
    search,
    page,
    sorting,
    lexicon_ids,
    own_only = false,
    sign_status = 'validated',
}) {
    const query_params = new URLSearchParams({
        search, page: String(page), sorting, own_only: own_only ? 'true' : 'false', sign_status,
    })
    lexicon_ids?.forEach(lex_id => query_params.append('lexicon_ids', lex_id))
    const data = await send_request({
        url: '/lexicons/search', method: 'GET', query: query_params, authenticated: true,
        error_messages: { 422: 'Les critères de recherche sont invalides.' },
    })
    return {
        entries: data['entries'].map(parse_lexicon_entry), total_pages: data['n_pages'],
    }
}

/**
 * Fetches the lexicons of the current user.
 *
 * @returns {Promise<LexiconMembership[]>}
 */
export async function get_lexicons() {
    const data = await send_request({
        url: '/lexicons/me', method: 'GET', authenticated: true,
    })
    return data.map(parse_lexicon_membership)
}

/**
 * Fetches a lexicon, with the membership of the current user.
 *
 * @param {string} lexicon_id
 * @returns {Promise<LexiconMembership>}
 */
export async function get_lexicon(lexicon_id) {
    const data = await send_request({
        url: '/lexicons/' + lexicon_id, method: 'GET', authenticated: true,
        error_messages: {
            403: 'Vous n\'avez pas accès à ce lexique.',
            404: 'Ce lexique n\'existe pas.',
        },
    })
    return parse_lexicon_membership(data)
}

/**
 * Fetches the members of a lexicon.
 *
 * @param {string} lexicon_id
 * @returns {Promise<import('$lib/entities/lexicon.js').LexiconMember[]>}
 */
export async function get_lexicon_members(lexicon_id) {
    return send_request({
        url: `/lexicons/${lexicon_id}/members`, method: 'GET', authenticated: true,
        error_messages: {
            400: 'Vous n\'avez pas les droits d\'accéder aux membres de ce lexique public.',
            404: 'Lexique non trouvé.',
        },
    })
}

/**
 * Fetches a sign.
 *
 * @param {string} lexicon_entry_id
 * @returns {Promise<LexiconEntry>}
 */
export async function get_lexicon_entry(lexicon_entry_id) {
    const data = await send_request({
        url: `/lexicon-entries/${lexicon_entry_id}`, method: 'GET', authenticated: true,
        error_messages: { 404: 'Signe non trouvé.' },
    })
    return parse_lexicon_entry(data)
}

/**
 * Creates a lexicon, administered by the current user.
 *
 * @param {string} name
 * @param {string} description
 * @param {string} source_url - Website of the lexicon (may be empty).
 * @returns {Promise<any>} The created lexicon, as sent by the API.
 */
export async function create_new_lexicon(name, description, source_url) {
    return send_request({
        url: `/lexicons/create`, method: 'POST', body: {
            name: name.trim(), description: description.trim(), source_url: source_url.trim(),
        }, authenticated: true,
        error_messages: { 422: 'Le nom du lexique doit faire entre 3 et 50 caractères.' },
    })
}

/**
 * Updates the information of a lexicon.
 *
 * @param {string} lexicon_id
 * @param {string} name
 * @param {string} description
 * @param {string} source_url - Website of the lexicon (may be empty).
 * @returns {Promise<any>} The updated lexicon, as sent by the API.
 */
export async function update_lexicon_info(lexicon_id, name, description, source_url) {
    return send_request({
        url: `/lexicons/${lexicon_id}`, method: 'PATCH', body: {
            name: name.trim(), description: description.trim(), source_url: source_url.trim(),
        }, authenticated: true,
        error_messages: {
            403: CANNOT_EDIT_MESSAGE,
            422: 'Le nom du lexique doit faire entre 3 et 50 caractères.',
        },
    })
}

/**
 * Asks to join a lexicon: the request waits for the approval of an administrator.
 *
 * @param {string} invitation_code - Code given by an administrator of the lexicon.
 * @returns {Promise<any>}
 */
export async function join_lexicon(invitation_code) {
    return send_request({
        url: `/lexicons/join`, method: 'POST', body: {
            invitation_code: invitation_code.trim(),
        }, authenticated: true,
        error_messages: {
            400: 'Vous êtes déjà membre ou en attente de ce lexique.',
            404: 'Le code d\'invitation est invalide.',
        },
    })
}

/**
 * Uploads a new sign.
 *
 * @param {Blob} video_blob - Video of the sign.
 * @param {string} mime_type - Bare MIME type of the video (without parameters), e.g. `video/webm`.
 * @param {string[]} words - French words of the sign.
 * @param {string[]} lexicon_ids - Lexicons the sign is added to.
 * @returns {Promise<LexiconEntry>}
 */
export async function upload_new_sign(video_blob, mime_type, words, lexicon_ids) {
    const form_data = new FormData()
    const file_ext = mime_type.split('/')[1]
    form_data.append('video_file', video_blob, 'video.' + file_ext)
    form_data.append('metadata', JSON.stringify({ words, lexicon_ids }))
    const entry_data = await send_request({
        url: `/lexicons/upload`, method: 'POST', authenticated: true, form_data,
        error_messages: {
            400: 'La vidéo ou les informations du signe sont invalides.',
            422: 'La vidéo ou les informations du signe sont invalides.',
        },
    })
    return parse_lexicon_entry(entry_data)
}

/**
 * Downloads a sign in the given format. The server converts the video first: it may take a few seconds.
 *
 * @param {string} entry_id - Id of the sign.
 * @param {string} extension - Format of the file (`gif`, `webp`, `mp4` or `webm`).
 * @returns {Promise<void>} Resolves once the browser has received the file.
 */
export async function download_sign(entry_id, extension) {
    await send_request({
        url: `/lexicon-entries/${entry_id}/download/${extension}`,
        method: 'GET',
        authenticated: true,
        download_file: `${entry_id}.${extension}`,
        error_messages: {
            404: 'Ce signe n\'existe plus.',
            500: `La conversion du signe au format ${extension.toUpperCase()} a échoué.`,
        },
    })
}

/**
 * Replaces the invitation code of a lexicon.
 *
 * @param {string} lexicon_id
 * @returns {Promise<{invitation_code: string}>} The lexicon, with its new code.
 */
export async function refresh_invitation_code(lexicon_id) {
    return send_request({
        url: `/lexicons/${lexicon_id}/refresh_code`, method: 'PATCH', authenticated: true,
        error_messages: { 403: CANNOT_EDIT_MESSAGE },
    })
}

/**
 * Makes a public lexicon private (only an administrator of the site can make it public again).
 *
 * @param {string} lexicon_id
 * @returns {Promise<any>}
 */
export async function switch_lexicon_to_private(lexicon_id) {
    return send_request({
        url: `/lexicons/${lexicon_id}/make_private`, method: 'PATCH', authenticated: true,
        error_messages: { 403: 'Vous n\'avez pas les droits de rendre le lexique privé.' },
    })
}

/**
 * Deletes a lexicon.
 *
 * @param {string} lexicon_id
 * @returns {Promise<any>}
 */
export async function delete_lexicon(lexicon_id) {
    return send_request({
        url: `/lexicons/${lexicon_id}`, method: 'DELETE', authenticated: true,
        error_messages: { 403: 'Vous n\'avez pas les droits de supprimer ce lexique.' },
    })
}
