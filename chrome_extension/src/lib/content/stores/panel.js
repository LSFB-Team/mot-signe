import {writable} from 'svelte/store'

/** @type {Writable<string>} */
export const current_panel = writable('translation')
