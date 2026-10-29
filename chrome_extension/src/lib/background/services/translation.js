import {send_request} from './api.js'
import {data_url_to_blob} from '../../shared/files.js'


export async function get_word_translations(word) {
    try {
        const translations = await send_request({
            url: "/lexicons/search",
            method: 'GET',
            authenticated: true,
            query: {
                limit: 20,
                search: word,
            }
        })
        // todo error handling
        return translations
    } catch (err) {
        throw new Error("Unable to fetch translations.")
    }
}


export async function upload_new_translation({video_b64, lexicon_ids, words, mime_type}) {
    const video_blob = await data_url_to_blob(video_b64)
    const form_data = new FormData()
    const file_ext = mime_type.split('/')[1]
    form_data.append('video_file', video_blob, 'video.' + file_ext)
    form_data.append('metadata', JSON.stringify({words, lexicon_ids}))
    try {
        await send_request({
            url: `/lexicons/upload`,
            method: 'POST',
            authenticated: true,
            form_data,
        })
        console.log(`[MOSI] Successfully uploaded new translation for words: ${words.join(", ")}.`)
    } catch (err) {
        console.log("[MOSI] Failed to upload new translation.")
        // todo error handling
        throw new Error("Unable to upload new translation.")
    }
}

