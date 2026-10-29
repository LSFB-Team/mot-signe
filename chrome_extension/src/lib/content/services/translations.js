import {send_message} from './chrome.js'
import {STATUS} from '../../shared/status_codes.js'
import {entry_from_data} from './lexical_entries.js'
import {blob_to_data_url, data_url_to_blob} from '../../shared/files.js'


export async function get_translations(word) {
    const response = await send_message('translate-word', {word})
    if (response.status === STATUS.ok) {
        const entries = [...response.data.translations.entries].map(entry_from_data)
        console.log(`[MOSI] Found ${entries.length} translations for the word: ${word}.`)
        return entries
    }
    // TODO : display error depending of the status
    console.log(`[MOSI] Could not get the translations of the word: ${word}.`)
    return []
}


export async function save_new_translation(lexicon_entry, selected_lexicon_ids, words) {
    words = new Set(words.map(w => w.trim().toLowerCase()))
    words = [...words]
    console.log(`[MOSI] Saving new translation for the words: ${words.join(', ')}`)
    const url_response = await fetch(lexicon_entry.video_url)
    const video_blob = await url_response.blob()
    const video_b64 = await blob_to_data_url(video_blob)

    const background_response = await send_message('upload-new-translation', {
        video_b64: video_b64,
        words,
        lexicon_ids: selected_lexicon_ids,
        mime_type: video_blob.type,
    })
    if (background_response.status !== STATUS.ok) {
        // todo error handling
        throw new Error("Unable to upload new translation.")
    }
}

