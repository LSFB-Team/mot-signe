import {send_message} from './chrome.js'
import {STATUS} from '../../shared/status_codes.js'
import {LexiconMembership, parse_lexicon_membership} from '../entities/lexicon.js'


/**
 * @returns {Promise<LexiconMembership[]>}
 */
export async function get_user_lexicons() {
    const response = await send_message('fetch-lexicons')
    if (response.status === STATUS.ok) {
        return response.data.lexicons.map(parse_lexicon_membership)
    } else {
        // todo error handling
        return []
    }
}
