
import { Lexicon, LexiconMembership } from '$lib/entities/lexicon.js'
import { LexiconEntry } from '$lib/entities/lexicon-entry.js'
import { API_HOST, send_request } from '$lib/services/api.service.js'
import { HttpError } from '$lib/errors/http-error.js'
import { NotFoundError } from '$lib/errors/not-found.js'
import { InternalServerError } from '$lib/errors/internal-server-error.js'
import { error as error_store } from '$lib/stores/error.js'
import { InvalidDataError } from '$lib/errors/invalid-data.js'
import { UnauthorizedError } from '$lib/errors/unauthorized.js'


export function parse_lexicon_entry(lexicon_entry_data) {
    const { id, words, lexicons, video_filename, mime_type, created_at, editable = false, approvable = false, author = null } = lexicon_entry_data
    let author_id = null
    if (author) {
        author_id = author.id
    }
    return new LexiconEntry({
        id,
        url: `${API_HOST}/static/videos/${video_filename}`,
        mime_type,
        words: words.map(({ id, word }) => ({ id, word })),
        lexicons: lexicons,
        created_at: new Date(created_at),
        editable,
        approvable,
        author_id,
    })
}

export function parse_lexicon_membership(lexicon_membership_data) {
    const {
        is_admin, is_approved, lexicon, nb_members, nb_pending_members, nb_entries, nb_pending_entries,
    } = lexicon_membership_data
    return new LexiconMembership({
        is_admin: is_admin,
        is_approved: is_approved,
        lexicon: new Lexicon(lexicon),
        nb_members: nb_members,
        nb_pending_members: nb_pending_members,
        nb_entries: nb_entries,
        nb_pending_entries: nb_pending_entries,
    })
}


export async function search_lexicon_entries({
    search,
    page,
    sorting,
    lexicon_ids,
    own_only = false,
    sign_status = 'validated',
}) {
    const query_params = new URLSearchParams({
        search, page, sorting, own_only: own_only ? 'true' : 'false', sign_status,
    })
    if (lexicon_ids && lexicon_ids.length > 0) {
        lexicon_ids.forEach(lex_id => (query_params.append('lexicon_ids', lex_id)))
    }
    const data = await send_request({
        url: '/lexicons/search', method: 'GET', query: query_params, authenticated: true,
    })
    // TODO ERROR HANDLING
    return {
        'entries': data['entries'].map(parse_lexicon_entry), 'total_pages': data['n_pages'],
    }
}

export async function get_lexicons() {
    const data = await send_request({
        url: '/lexicons/me', method: 'GET', authenticated: true,
    })
    // TODO ERROR HANDLING
    return data.map(parse_lexicon_membership)
}

export async function get_lexicon(lexicon_id) {
    const data = await send_request({
        url: '/lexicons/' + lexicon_id, method: 'GET', authenticated: true,
    })
    // TODO ERROR HANDLING
    return parse_lexicon_membership(data)
}


export async function get_lexicon_members(lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicons/${lexicon_id}/members`, method: 'GET', authenticated: true,
        })
    } catch (err) {
        let error_details
        if (err instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Lexique non trouvé.')
            } else if (status === 400) {
                error_details = new UnauthorizedError('Vous n\'avez pas les droits d\'accéder au membres de ce lexique publique.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function get_lexicon_entry(lexicon_entry_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicon-entries/${lexicon_entry_id}`, method: 'GET', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Signe non trouvé.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return parse_lexicon_entry(data)
}

export async function create_new_lexicon(name, description, source_url) {
    const data = await send_request({
        url: `/lexicons/create`, method: 'POST', body: {
            name: name.trim(), description: description.trim(), source_url: source_url.trim(),
        }, authenticated: true,
    })
    return data
}

export async function update_lexicon_info(lexicon_id, name, description, source_url) {
    let data

    try {
        const data = await send_request({
            url: `/lexicons/${lexicon_id}`, method: 'PATCH', body: {
                name: name.trim(), description: description.trim(), source_url: source_url.trim(),
            }, authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 403) {
                error_details = new NotFoundError('Vous ne pouvez pas éditer ces informations.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function join_lexicon(invitation_code) {
    const data = await send_request({
        url: `/lexicons/join`, method: 'POST', body: {
            invitation_code: invitation_code.trim(),
        }, authenticated: true,
    })
    return data
}


/**
 * @param {Blob} video_blob
 * @param {string} mime_type
 * @param {string[]} words
 * @param {string[]} lexicon_ids
 * @returns {Promise<LexiconEntry>}
 */
export async function upload_new_sign(video_blob, mime_type, words, lexicon_ids) {
    const form_data = new FormData()
    const file_ext = mime_type.split('/')[1]
    form_data.append('video_file', video_blob, 'video.' + file_ext)
    form_data.append('metadata', JSON.stringify({ words, lexicon_ids }))
    try {
        const entry_data = await send_request({
            url: `/lexicons/upload`, method: 'POST', authenticated: true, form_data,
        })
        return parse_lexicon_entry(entry_data)
    } catch (err) {
        if (err instanceof HttpError) {
            const { status } = err
            if (status === 400) {
                throw new InvalidDataError()
            }
            throw new InternalServerError()
        }
        throw err
    }
}

export async function download_sign(entry_id, extension) {
    try {
        await send_request({
            url: `/lexicon-entries/${entry_id}/download/${extension}`,
            method: 'GET',
            authenticated: true,
            download_file: `${entry_id}.${extension}`,
        })
    } catch (error) {
        // TODO
    }
}


export async function refresh_invitation_code(lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicons/${lexicon_id}/refresh_code`, method: 'PATCH', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 403) {
                error_details = new NotFoundError('Vous ne pouvez pas éditer ces informations.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}


export async function switch_lexicon_to_private(lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicons/${lexicon_id}/make_private`, method: 'PATCH', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 403) {
                error_details = new NotFoundError('Vous n\'avez pas les droits de rendre le lexique privé.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function delete_lexicon(lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicons/${lexicon_id}`, method: 'DELETE', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 403) {
                error_details = new UnauthorizedError('Vous n\'avez pas les droits de supprimer ce lexique.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}