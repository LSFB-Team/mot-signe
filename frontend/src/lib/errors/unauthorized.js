import {UNAUTHORIZED} from '$lib/errors/error-codes.js'


export class UnauthorizedError extends Error {
    constructor(message) {
        super()
        this.message = message
        this.code = UNAUTHORIZED
    }
}
