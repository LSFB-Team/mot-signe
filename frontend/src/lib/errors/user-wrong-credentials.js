import {USER_WRONG_CREDENTIALS} from '$lib/errors/error-codes.js'


export class UserWrongCredentialsError extends Error {
    constructor(message="Le nom d'utilisateur ou le mot de passe est incorrect.") {
        super()
        this.message = message
        this.code = USER_WRONG_CREDENTIALS
    }
}
