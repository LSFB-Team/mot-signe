import {send_request} from '$lib/services/api.service.js'


export async function remove_member_from_lexicon(lexicon_id, removed_member_id) {
    const data = await send_request({
        url: `/lexicons/${lexicon_id}/members/${removed_member_id}`, method: 'DELETE', authenticated: true,
    })
    // TODO error handling
    return data
}


export async function update_member_status(lexicon_id, member_id, is_approved, is_admin) {
    const data = await send_request({
        url: `/lexicons/${lexicon_id}/members/${member_id}/status`,
        method: 'PATCH',
        body: {is_approved, is_admin},
        authenticated: true,
    })
    // TODO error handling
    return data
}
