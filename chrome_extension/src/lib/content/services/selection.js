/**
 * Check if a selection (selected range) only contains text.
 * @param {Range} range - selected range.
 * @return {boolean} - true if the selected range only contains text.
 */
function is_textual_selection(range) {
    let is_text_only = true
    const nodes = range.cloneContents().childNodes
    nodes.forEach(node => {
        if (node.nodeType !== Node.TEXT_NODE) {
            is_text_only = false
        }
    })
    return is_text_only
}

/**
 * Return the selected word if the user has selected one.
 * @return {string|null} - return the selected word if valid. Otherwise, returns null.
 */
export function get_selected_word_if_any() {
    const selection = window.getSelection()

    const selected_text = selection.toString().toLowerCase().trim()
    if (selected_text.length < 1) {
        return null
    }

    const range = selection.getRangeAt(0);
    if (!is_textual_selection(range)) {
        return null
    }

    return selected_text
}
