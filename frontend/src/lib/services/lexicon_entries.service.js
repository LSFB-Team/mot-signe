import { send_request } from '$lib/services/api.service.js'
import { HttpError } from '$lib/errors/http-error.js'
import { NotFoundError } from '$lib/errors/not-found.js'
import { InternalServerError } from '$lib/errors/internal-server-error.js'
import { error as error_store } from '$lib/stores/error.js'

export async function share_entry_in_lexicon(entry_id, lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicon-entries/${entry_id}/share/${lexicon_id}`, method: 'POST', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Le signe ou le lexique n\'existe pas.')
            } else if (status === 403) {
                error_details = new NotFoundError('Vous n\'avez pas les droits de partager ce signe dans ce lexique.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}


export async function unshare_entry_in_lexicon(entry_id, lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicon-entries/${entry_id}/unshare/${lexicon_id}`, method: 'DELETE', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Le signe ou le lexique n\'existe pas.')
            } else if (status === 403) {
                error_details = new NotFoundError('Vous n\'avez pas de changer la visibilité de ce signe dans ce lexique.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function approve_entry_in_lexicon(entry_id, lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicon-entries/${entry_id}/lexicons/${lexicon_id}/accept`, method: 'PATCH', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Le signe ou le lexique n\'existe pas.')
            } else if (status === 403) {
                error_details = new NotFoundError('Vous n\'avez pas les droits d\'effectuer cette opération.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function reject_entry_in_lexicon(entry_id, lexicon_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicon-entries/${entry_id}/lexicons/${lexicon_id}/reject`, method: 'PATCH', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Le signe ou le lexique n\'existe pas.')
            } else if (status === 403) {
                error_details = new NotFoundError('Vous n\'avez pas les droits d\'effectuer cette opération.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}

export async function delete_lexicon_entry(entry_id) {
    let data
    try {
        data = await send_request({
            url: `/lexicon-entries/${entry_id}`, method: 'DELETE', authenticated: true,
        })
    } catch (error) {
        let error_details
        if (error instanceof HttpError) {
            const { status } = error
            if (status === 404) {
                error_details = new NotFoundError('Le signe ou le lexique n\'existe pas.')
            } else if (status === 403) {
                error_details = new NotFoundError('Vous n\'avez pas les droits de supprimer ce signe.')
            } else {
                error_details = new InternalServerError()
            }
            error_store.set(error_details)
            throw error_details
        }
    }
    return data
}