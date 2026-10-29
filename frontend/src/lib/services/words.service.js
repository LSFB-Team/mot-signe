import {send_request} from '$lib/services/api.service.js'
import {LexiconEntry} from '$lib/entities/lexicon-entry.js'
import {parse_lexicon_entry} from '$lib/services/lexicons.service.js'

/**
 * @param {string} sign_id - Identifier of the sign that will contain the new word.
 * @param {string} new_word - Name of the added word.
 * @returns {Promise<LexiconEntry>}
 */
export async function add_word_to_sign(sign_id, new_word) {
    const lexicon_data = await send_request({
        url: `/lexicon-entries/${sign_id}/words`,
        method: 'POST',
        body: {new_word},
        authenticated: true,
    })
    // TODO error handling
    return parse_lexicon_entry(lexicon_data)
}

/**
 * @param {string} sign_id - Identifier of the sign that will contain the new word.
 * @param {string} word_id - Identifier of the word that is updated.
 * @param {string} new_word - Name of the added word.
 * @returns {Promise<LexiconEntry>}
 */
export async function update_sign_word(sign_id, word_id, new_word) {
    const lexicon_data = await send_request({
        url: `/lexicon-entries/${sign_id}/words/${word_id}`,
        method: 'PATCH',
        body: {new_word},
        authenticated: true,
    })
    // TODO error handling
    return parse_lexicon_entry(lexicon_data)
}

/**
 * @param {string} sign_id - Identifier of the sign that contains the deleted word.
 * @param {string} word_id - Identifier of the word that is deleted.
 * @returns {Promise<LexiconEntry>}
 */
export async function delete_sign_word(sign_id, word_id) {
    const lexicon_data = await send_request({
        url: `/lexicon-entries/${sign_id}/words/${word_id}`,
        method: 'DELETE',
        authenticated: true,
    })
    // TODO error handling
    return parse_lexicon_entry(lexicon_data)
}
