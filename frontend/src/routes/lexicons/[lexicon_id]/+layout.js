import {error, redirect} from '@sveltejs/kit'
import {browser} from '$app/environment'
import {get_lexicon} from '$lib/services/lexicons.service.js'


export async function load({params, route}) {
    if (!browser) {
        return
    }
    const lexicon_id = params.lexicon_id
    if (route.id === '/lexicons/[lexicon_id]') {
        throw redirect(307, `/lexicons/${lexicon_id}/signs`)
    }
    try {
        const lexicon_membership = await get_lexicon(lexicon_id)
        return {
            lexicon_id: params.lexicon_id,
            lexicon_membership: lexicon_membership,
        }
    } catch (err) {
        throw error(404, 'Lexicon not found.')
    }
}