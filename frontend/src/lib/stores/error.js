import {writable} from 'svelte/store'

/**
 * @type {Writable<{message: string, code: number} | null>}
 */
export const error = writable(null)
