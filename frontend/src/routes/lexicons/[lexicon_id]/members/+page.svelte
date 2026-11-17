<script>
    import { onMount } from 'svelte'
    import MemberList from '$lib/components/members/member-list.svelte'
    import TaskStatus from '$lib/components/feedback/task-status.svelte'

    import { get_lexicon_members } from '$lib/services/lexicons.service.js'
    import { remove_member_from_lexicon, update_member_status } from '$lib/services/members.service.js'
    import { AsyncTask } from '$lib/utils/async-task.svelte.js'
    import { report_error } from '$lib/errors/report-error.js'

    /**
     * @typedef {import('$lib/entities/lexicon.js').LexiconMember} LexiconMember
     */

    let { data } = $props()
    let lexicon_membership = $derived(data.lexicon_membership)

    /** Loading of the members: its errors are shown on the page. */
    const members_loading = new AsyncTask(get_lexicon_members, { report: false })

    /** @type {LexiconMember[] | undefined} */
    let members = $derived(members_loading.result)
    /** @type {LexiconMember[]} */
    let approved_members = $derived(members?.filter(member => member.is_approved) ?? [])
    /** @type {LexiconMember[]} */
    let pending_members = $derived(members?.filter(member => !member.is_approved) ?? [])

    /**
     * Fetches the members again.
     */
    function update_members() {
        if (data.lexicon_id) {
            members_loading.run(data.lexicon_id)
        }
    }

    /**
     * Runs an action on a member, then fetches the members again; failures are notified.
     *
     * @param {(lexicon_id: string) => Promise<unknown>} action - Call to a service, given the lexicon id.
     */
    async function update_then_refresh(action) {
        if (!lexicon_membership) {
            return
        }
        try {
            await action(lexicon_membership.lexicon.id)
        } catch (error) {
            report_error(error)
            return
        }
        update_members()
    }

    /**
     * Removes a member from the lexicon (or rejects a membership request).
     *
     * @param {string} member_id
     */
    function handle_delete_user(member_id) {
        // TODO: add modal, cause it's better
        return update_then_refresh((lexicon_id) => remove_member_from_lexicon(lexicon_id, member_id))
    }

    /**
     * @param {string} member_id
     * @param {boolean} is_approved
     * @param {boolean} is_admin
     */
    function handle_change_member_status(member_id, is_approved, is_admin) {
        return update_then_refresh(
            (lexicon_id) => update_member_status(lexicon_id, member_id, is_approved, is_admin),
        )
    }

    onMount(update_members)
</script>

<section>
    {#if !members || members_loading.error}
        <TaskStatus task={members_loading} loading_text="Chargement des membres..." on_retry={update_members} />
    {/if}
    {#if lexicon_membership && members}
        {#if pending_members.length > 0}
            <h3>Membres en attente</h3>
            <MemberList
                    members={pending_members}
                    show_admin_actions={lexicon_membership.is_admin}
                    is_pending_list={true}
                    on_delete_member={handle_delete_user}
                    on_update_member_status={handle_change_member_status}
            ></MemberList>
        {/if}
        {#if approved_members.length > 0}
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
