
export class HttpError extends Error {
    constructor(message, status_code) {
        super()
        this.message = message
        this.status = status_code
    }
}