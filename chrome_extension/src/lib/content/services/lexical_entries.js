import {LexicalEntry} from '../entities/lexical_entry.js'
import {Word} from '../entities/word.js'
import {EntryToLexicon} from '../entities/entry_to_lexicon.js'
import {Lexicon} from '../entities/lexicon.js'
import {recording} from '../stores/recording.js'
import {selected_word} from '../stores/word.js'
import {get} from 'svelte/store'
import {BACKEND_URL} from './urls.js'

export function entry_from_data(data) {
    const video_dir_url = `${BACKEND_URL}/static/videos`

    return new LexicalEntry({
        ...data,
        video_url: `${video_dir_url}/${data.video_filename}`,
        video_ext: data.video_filename.split('.').pop().toLowerCase(),
        words: data.words.map(word_data => new Word(word_data)),
        lexicons: data.lexicons.map(entry_data => new EntryToLexicon({
            ...entry_data,
            lexicon: new Lexicon(entry_data.lexicon),
        })),
    })
}

export function get_current_recording_entry() {
    /** @type {Blob | null} */
    const recording_blob = get(recording)
    /** @type {string | null} */
    const word = get(selected_word)
    if ((!recording_blob) || (!word)) {
        // TODO: Display error message and go back to translation page?
        return null
    }
    return new LexicalEntry({
        id: 'unknown',
        video_url: URL.createObjectURL(recording_blob),
        video_ext: 'webm',
        created_at: new Date(),
        gloss: word,
        author: null,
        lexicons: [],
        words: [new Word({
            id: 'unknown',
            word: word,
            normalized: 'unknown',
        })],
    })
}
