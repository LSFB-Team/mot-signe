import {writable} from 'svelte/store'

/** @type {Writable<string|null>} */
export const selected_word = writable(null)
