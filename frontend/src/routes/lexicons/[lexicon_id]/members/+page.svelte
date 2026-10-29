<script>
    import {onMount} from 'svelte'
    import MemberList from '$lib/components/members/member-list.svelte'

    import {get_lexicon_members} from '$lib/services/lexicons.service.js'
    import {remove_member_from_lexicon, update_member_status} from '$lib/services/members.service.js'

    /**
     * @typedef {import('$lib/entities/lexicon.js').LexiconMember} LexiconMember
     */

    let {data} = $props()
    let lexicon_membership = $derived(data.lexicon_membership)

    /** @type {LexiconMember[] | null} */
    let members = $state(null)
    /** @type {LexiconMember[] | null} */
    let approved_members = $derived.by(() => {
        if (!members) {
            return null
        }
        return members.filter(member => member.is_approved)
    })
    /** @type {LexiconMember[] | null} */
    let pending_members = $derived.by(() => {
        if (!members) {
            return null
        }
        return members.filter(member => !member.is_approved)
    })

    async function update_members() {
        try {
            members = await get_lexicon_members(data.lexicon_id)
        } catch {
            // TODO: check if this is right to do nothing here
        }
    }

    /**
     * @param {string} member_id
     */
    async function handle_delete_user(member_id) {
        if (!lexicon_membership) {
            return
        }
        // TODO: add modal, cause it's better
        try {
            await remove_member_from_lexicon(lexicon_membership.lexicon.id, member_id)
        } catch {
            return
        }
        await update_members()
    }

    /**
     * @param {string} member_id
     * @param {boolean} is_approved
     * @param {boolean} is_admin
     */
    async function handle_change_member_status(member_id, is_approved, is_admin) {
        if (!lexicon_membership) {
            return
        }
        try {
            await update_member_status(lexicon_membership.lexicon.id, member_id, is_approved, is_admin)
        } catch {
            return
        }
        await update_members()
    }

    onMount(() => (update_members().then()))
</script>

<section>
    {#if lexicon_membership && members}
        {#if pending_members && pending_members.length > 0}
            <h3>Membres en attente</h3>
            <MemberList
                    members={pending_members}
                    show_admin_actions={lexicon_membership.is_admin}
                    is_pending_list={true}
                    on_delete_member={handle_delete_user}
                    on_update_member_status={handle_change_member_status}
            ></MemberList>
        {/if}
        {#if approved_members && approved_members.length > 0}
            <h3>Membres</h3>
            <MemberList
                    members={approved_members}
                    show_admin_actions={lexicon_membership.is_admin}
                    on_delete_member={handle_delete_user}
                    on_update_member_status={handle_change_member_status}
            ></MemberList>
        {/if}
    {/if}
</section>
