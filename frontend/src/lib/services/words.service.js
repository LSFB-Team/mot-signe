import { send_request } from '$lib/services/api.service.js'
import { parse_lexicon_entry } from '$lib/services/lexicons.service.js'

/**
 * API calls about the French words of a sign.
 * Every function throws an `AppError` (see `$lib/errors/app-error.js`) on failure.
 *
 * @module
 */

/**
 * @typedef {import('$lib/entities/lexicon-entry.js').LexiconEntry} LexiconEntry
 */

/** Messages of the errors of this module, by HTTP status. */
const ERROR_MESSAGES = {
    400: 'Ce mot est invalide ou déjà associé au signe.',
    403: 'Vous n\'avez pas les droits de modifier les mots de ce signe.',
    404: 'Le signe ou le mot n\'existe pas.',
    422: 'Ce mot est invalide.',
}

/**
 * Adds a word to a sign.
 *
 * @param {string} sign_id - Identifier of the sign that will contain the new word.
 * @param {string} new_word - Name of the added word.
 * @returns {Promise<LexiconEntry>} The updated sign.
 */
export async function add_word_to_sign(sign_id, new_word) {
    const lexicon_data = await send_request({
        url: `/lexicon-entries/${sign_id}/words`,
        method: 'POST',
        body: { new_word },
        authenticated: true,
        error_messages: ERROR_MESSAGES,
    })
    return parse_lexicon_entry(lexicon_data)
}

/**
 * Renames a word of a sign.
 *
 * @param {string} sign_id - Identifier of the sign that contains the word.
 * @param {string} word_id - Identifier of the word that is updated.
 * @param {string} new_word - New name of the word.
 * @returns {Promise<LexiconEntry>} The updated sign.
 */
export async function update_sign_word(sign_id, word_id, new_word) {
    const lexicon_data = await send_request({
        url: `/lexicon-entries/${sign_id}/words/${word_id}`,
        method: 'PATCH',
        body: { new_word },
        authenticated: true,
        error_messages: ERROR_MESSAGES,
    })
    return parse_lexicon_entry(lexicon_data)
}

/**
 * Removes a word from a sign.
 *
 * @param {string} sign_id - Identifier of the sign that contains the deleted word.
 * @param {string} word_id - Identifier of the word that is deleted.
 * @returns {Promise<LexiconEntry>} The updated sign.
 */
export async function delete_sign_word(sign_id, word_id) {
    const lexicon_data = await send_request({
        url: `/lexicon-entries/${sign_id}/words/${word_id}`,
        method: 'DELETE',
        authenticated: true,
        error_messages: ERROR_MESSAGES,
    })
    return parse_lexicon_entry(lexicon_data)
}
