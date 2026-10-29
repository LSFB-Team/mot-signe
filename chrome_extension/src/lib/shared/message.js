import {STATUS} from './status_codes.js'

export class Message {
    constructor({name = 'response', text = '', status_code = STATUS.ok, data = {}}) {
        this.name = name
        this.text = text
        this.status = status_code
        this.data = data
    }
}
