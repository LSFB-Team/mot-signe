import {writable} from 'svelte/store'

/** @type {Writable<import("../entities/user.js").User | null>} */
export const current_user = writable(null)
