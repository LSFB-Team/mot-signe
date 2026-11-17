import { redirect } from '@sveltejs/kit'
import { browser } from '$app/env'
import { get_lexicon } from '$lib/services/lexicons.service.js'

/**
 * Loads the lexicon and the membership of the current user.
 * Its errors (`AppError`: not found, no access, server unreachable...) are turned into the error page
 * by `handleError` (`src/hooks.client.js`), with their status and French message.
 *
 * @type {import('./$types').LayoutLoad}
 */
export async function load({ params, route }) {
    if (!browser) {
        return
    }
    const lexicon_id = params.lexicon_id
    if (route.id === '/lexicons/[lexicon_id]') {
        redirect(307, `/lexicons/${lexicon_id}/signs`)
    }
    return {
        lexicon_id,
        lexicon_membership: await get_lexicon(lexicon_id),
    }
}
