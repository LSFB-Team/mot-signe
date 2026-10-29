import {User} from './user.js'


export class LexicalEntry {

    /**
     *
     * @class
     * @param {Object} options - The configuration object for the lexical entry.
     * @param {string} options.id
     * @param {string} options.video_url
     * @param {string} options.video_ext
     * @param {Date} options.created_at
     * @param {string} options.gloss
     * @param {User | null} options.author
     * @param {EntryToLexicon[]} options.lexicons
     * @param {Word[]} options.words
     * @param {boolean} [editable=false]
     */
    constructor(
        {
            id,
            video_url,
            video_ext,
            created_at,
            gloss,
            author,
            lexicons,
            words,
            editable = false,
            just_recorded=false,
        }
    ) {
        this.id = id
        this.video_url = video_url
        this.video_ext = video_ext
        this.created_at = created_at
        this.gloss = gloss
        this.author = author
        this.lexicons = lexicons
        this.words = words
        this.editable = editable
        this.just_recorded = just_recorded
    }
}
