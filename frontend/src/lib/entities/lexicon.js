import { User } from '$lib/entities/user.js'

export class Lexicon {
    constructor({ id, name, description, source_url, is_public, invitation_code }) {
        this.id = id
        this.name = name
        this.description = description
        this.source_url = source_url
        this.is_public = is_public
        this.invitation_code = invitation_code
    }
}

export class LexiconMembership {
    constructor({ is_admin, is_approved, lexicon, nb_members, nb_pending_members, nb_entries, nb_pending_entries }) {
        this.is_admin = is_admin
        this.is_approved = is_approved
        this.lexicon = lexicon
        this.nb_members = nb_members
        this.nb_pending_members = nb_pending_members
        this.nb_entries = nb_entries
        this.nb_pending_entries = nb_pending_entries
    }
}

export class LexiconMember {
    /**
     * @param {Object} options - The options object to initialize the instance.
     * @param {boolean} options.is_admin - Indicates if the user has administrative privileges.
     * @param {boolean} options.is_approved - Indicates if the user is approved.
     * @param {User} options.member - The member object containing additional user details.
     * @return {void}
     */
    constructor({ is_admin, is_approved, member }) {
        this.is_admin = is_admin
        this.is_approved = is_approved
        this.member = member
    }
}
