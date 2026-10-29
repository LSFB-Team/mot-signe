import {INTERNAL_SERVER_ERROR} from '$lib/errors/error-codes.js'


export class InternalServerError extends Error {
    constructor(message="Une erreur interne au serveur est survenue") {
        super()
        this.message = message
        this.code = INTERNAL_SERVER_ERROR
    }
}