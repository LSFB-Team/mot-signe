
export class Word {

    /**
     * Represents a word with its associated properties.
     *
     * @param {Object} option - The options for creating a Word instance.
     * @param {string} option.id - The unique identifier for the word.
     * @param {string} option.word - The actual word.
     * @param {string} option.normalized - The normalized version of the word.
     * @param {string} [option.definition] - The definition or meaning of the word.
     */
    constructor({id, word, normalized, definition}) {
        this.id = id
        this.word = word
        this.normalized = normalized
        this.definition = definition
    }
}
