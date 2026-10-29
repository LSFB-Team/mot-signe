export class LexiconEntry {
    /**
     *
     * @param {string} id
     * @param {string} url
     * @param {string} mime_type
     * @param {{id: string, word: string}[]} words
     * @param {string[]} lexicons
     * @param {Date} created_at
     * @param {boolean} editable
     * @param {boolean} approvable
     * @param {string | null} author_id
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
