<script>
    import MemberRow from "./member-row.svelte";

    /**
     * @typedef {import('$lib/entities/lexicon.js').LexiconMember} LexiconMember
     */

    /**
     * @typedef {Object} MemberListProps
     * @property {LexiconMember[]} members - Information about the members including their permissions.
     * @property {boolean} show_admin_actions - Whether the current user has admin privileges to perform actions
     * @property {boolean} [is_pending_list=false] - Whether the current member list shows pending members.
     * @property {(member_id: string) => Promise<void>} on_delete_member - Callback function when a member is deleted
     * @property {(member_id: string, is_approved: boolean, is_admin: boolean) => Promise<void>} on_update_member_status - Callback function when member's status or role is updated
     */

    /** @type {MemberListProps} */
    let {
        members,
        show_admin_actions,
        is_pending_list = false,
        on_delete_member,
        on_update_member_status,
    } = $props();
</script>

<table class="member-list table table-striped">
    <thead>
        <tr>
            <th scope="col">Nom d'utilisateur</th>
            <th scope="col">Nom</th>
            <th scope="col">Prénom</th>
            {#if !is_pending_list}
                <th scope="col">Administrateur</th>
            {/if}
            {#if show_admin_actions}
                <th scope="col">Actions</th>
            {/if}
        </tr>
    </thead>
    <tbody>
        {#each members as member_info}
            <MemberRow
                {member_info}
                {show_admin_actions}
                {is_pending_list}
                {on_delete_member}
                {on_update_member_status}
            ></MemberRow>
        {/each}
    </tbody>
</table>

<style>
    @media (max-width: 992px) {
        .member-list {
            font-size: 1.2rem;
        }

        .member-list :global(.btn) {
            --bs-btn-font-size: 1rem;
        }
    }
</style>
