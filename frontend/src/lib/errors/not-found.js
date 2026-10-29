import {NOT_FOUND} from '$lib/errors/error-codes.js'


export class NotFoundError extends Error {
    constructor(message) {
        super()
        this.message = message
        this.code = NOT_FOUND
    }
}
