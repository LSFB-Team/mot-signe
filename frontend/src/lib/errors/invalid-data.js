import {INVALID_DATA} from '$lib/errors/error-codes.js'


export class InvalidDataError extends Error {
    constructor(message="Les données fournies sont invalides.") {
        super()
        this.message = message
        this.code = INVALID_DATA
    }
}
