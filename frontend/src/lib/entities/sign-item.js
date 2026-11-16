/**
 * Conversion helpers between the MOSI entities (as returned by the API services)
 * and the plain data shapes expected by the `sign-language-widgets` components.
 *
 * @module
 */

/**
 * @typedef {import('sign-language-widgets').SignItem} SignItem
 * @typedef {import('sign-language-widgets').TagItem} TagItem
 * @typedef {import('$lib/entities/lexicon-entry.js').LexiconEntry} LexiconEntry
 */

/**
 * Converts the words of a lexicon entry to the tags displayed by the widgets
 * (`TagList`, `SignCard`, `SignGroup`).
 *
 * @param {{id: string, word: string}[]} words - Words as stored in a `LexiconEntry`.
 * @returns {TagItem[]} The same words as `{ id, text }` items.
 */
export function to_tag_items(words) {
    return words.map(({ id, word }) => ({ id, text: word }))
}

/**
 * Converts a lexicon entry to the sign displayed by the widgets
 * (`SignCard`, `SignListItem`, `SignGroup`).
 *
 * @param {LexiconEntry} entry - Lexicon entry fetched from the API.
 * @param {{highlighted?: boolean}} [options] - Display options.
 * `highlighted` outlines the sign (e.g. when it is waiting for an approval).
 * @returns {SignItem} The sign, ready to be given to a widget.
 */
export function to_sign_item(entry, { highlighted = false } = {}) {
    return {
        id: entry.id,
        src: entry.url,
        words: to_tag_items(entry.words),
        editable: entry.editable,
        highlighted,
    }
}
