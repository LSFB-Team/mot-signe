
export class Lexicon {
    constructor({id, name, description, is_public}) {
        this.id = id
        this.name = name
        this.description = description
        this.is_public = is_public
    }
}

export class LexiconMembership {
    constructor({is_admin, is_approved, lexicon, nb_entries, nb_members, nb_pending_entries, nb_pending_members}) {
        this.is_admin = is_admin
        this.is_approved = is_approved
        this.lexicon = lexicon
        this.nb_entries = nb_entries
        this.nb_members = nb_members
        this.nb_pending_entries = nb_pending_entries
        this.nb_pending_members = nb_pending_members
    }
}


export function parse_lexicon_membership(lexicon_membership) {
    const membership = new LexiconMembership(lexicon_membership)
    membership.lexicon = new Lexicon(membership.lexicon)
    return membership
}


