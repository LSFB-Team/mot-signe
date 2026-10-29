import {writable} from 'svelte/store'
import {User} from '$lib/entities/user.js'

/** @type {Writable<User | null>} */
export const user = writable(null)
/** @type {Writable<boolean>} */
export const tried_auto_login = writable(false)
