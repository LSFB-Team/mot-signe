/**
 * Represents a lexicon entry in the lexicon with its approval and rejection status.
 *
 * This class is used to model an entry's state in relation to its inclusion
 * in a lexicon. It contains information about whether the entry is approved,
 * rejected by an admin, and the associated lexicon data.
 *
 * @class
 * @param {Object} options - The configuration object for EntryToLexicon.
 * @param {boolean} options.approved - Indicates whether the entry has been approved.
 * @param {boolean} options.rejected_by_admin - Indicates if the entry was rejected by an admin.
 * @param {Lexicon} options.lexicon - The lexicon data or related properties of the entry.
 */
export class EntryToLexicon {
    constructor({approved, rejected_by_admin, lexicon}) {
        this.approved = approved
        this.rejected_by_admin = rejected_by_admin
        this.lexicon = lexicon
    }
}
