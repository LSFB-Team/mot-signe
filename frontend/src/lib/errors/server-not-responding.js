import {SERVER_NOT_RESPONDING} from '$lib/errors/error-codes.js'


export class ServerNotRespondingError extends Error {
    constructor(message = 'Impossible de contacter le serveur.') {
        super()
        this.message = message
        this.code = SERVER_NOT_RESPONDING
    }
}