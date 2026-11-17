/**
 * @typedef {Object} LexiconSharing - Sharing of a sign in a lexicon.
 * @property {import('$lib/entities/lexicon.js').Lexicon} lexicon - Lexicon the sign is shared in.
 * @property {boolean} approved - If true, an administrator of the lexicon approved the sign.
 * @property {boolean} rejected_by_admin - If true, an administrator of the lexicon rejected the sign.
 */

/**
 * A sign: its video and its French words, with the lexicons it is shared in.
 */
export class LexiconEntry {
    /**
     * @param {Object} options
     * @param {string} options.id
     * @param {string} options.url - URL of the video.
     * @param {string} options.mime_type - MIME type of the video.
     * @param {{id: string, word: string}[]} options.words - French words of the sign.
     * @param {LexiconSharing[]} options.lexicons - Lexicons the sign is shared in.
     * @param {Date} options.created_at
     * @param {boolean} options.editable - If true, the current user can edit the sign.
     * @param {boolean} options.approvable - If true, the current user can approve the sign.
     * @param {string | null} [options.author_id=null] - Id of the author, if known.
     */
    constructor(
        {
            id,
            url,
            mime_type,
            words,
            lexicons,
            created_at,
            editable,
            approvable,
            author_id = null,
        }
    ) {
        this.id = id
        this.url = url
        this.mime_type = mime_type
        this.words = words
        this.lexicons = lexicons
        this.created_at = created_at
        this.editable = editable
        this.approvable = approvable
        this.author_id = author_id
    }
}
