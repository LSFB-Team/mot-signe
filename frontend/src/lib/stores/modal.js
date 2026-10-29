import {writable} from 'svelte/store'
import {LexiconEntry} from '$lib/entities/lexicon-entry.js'

/** @type {Writable<LexiconEntry | null>} */
export const sign_in_modal = writable(null)
