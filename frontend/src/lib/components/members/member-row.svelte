<script>
    import { user as current_user } from "$lib/stores/user.js";

    /**
     * @typedef {import('$lib/entities/lexicon.js').LexiconMember} LexiconMember
     */

    /**
     * @typedef {Object} MemberRowProps
     * @property {LexiconMember} member_info - Information about the member including their permissions.
     * @property {boolean} show_admin_actions - Whether the current user has admin privileges to perform actions
     * @property {boolean} is_pending_list - Whether the current user has admin privileges to perform actions
     * @property {(member_id: string) => Promise<void>} on_delete_member - Callback function when a member is deleted
     * @property {(member_id: string, is_approved: boolean, is_admin: boolean) => Promise<void>} on_update_member_status - Callback function when member's status or role is updated
     */

    /** @type {MemberRowProps} */
    let {
        member_info,
        show_admin_actions,
        is_pending_list = false,
        on_delete_member,
        on_update_member_status,
    } = $props();
    let member = $derived(member_info.member);
</script>

<tr class="member-row">
    <td>{member_info.member.username}</td>
    <td>{member_info.member.lastname}</td>
    <td>{member_info.member.firstname}</td>
    {#if member_info.is_approved}
        <td>
            {#if member_info.is_admin}
                <span class="badge bg-success">Oui</span>
            {:else if !member_info.is_admin}
                <span class="badge bg-danger">Non</span>
            {/if}
        </td>
    {/if}
    {#if show_admin_actions}
        {#if member_info.is_approved && $current_user && member.id === $current_user.id}
            <td></td>
        {:else if !is_pending_list}
            <td class="member-row_actions">
                <button
                    class="btn btn-outline-danger btn-sm"
                    onclick={() => on_delete_member(member.id)}
                >
                    Supprimer membre
                </button>
                {#if !member_info.is_admin}
                    <button
                        class="btn btn-primary btn-sm"
                        onclick={() =>
                            on_update_member_status(member.id, true, true)}
                    >
                        Promouvoir au rang d'administrateur
                    </button>
                {/if}
                {#if member_info.is_admin}
                    <button
                        class="btn btn-secondary btn-sm"
                        onclick={() =>
                            on_update_member_status(member.id, true, false)}
                    >
                        Retirer les droits d'administration
                    </button>
                {/if}
            </td>
        {:else}
            <td class="member-row_actions">
                <button
                    class="btn btn-danger btn-lg"
                    onclick={() => on_delete_member(member.id)}
                >
                    Rejeter
                </button>
                <button
                    class="btn btn-success btn-lg"
                    onclick={() =>
                        on_update_member_status(member.id, true, false)}
                >
                    Ajouter au lexique
                </button>
            </td>
        {/if}
    {/if}
</tr>

<style>
    .member-row {
        vertical-align: middle;
    }

    .member-row_actions {
        display: flex;
        flex-wrap: wrap;
        gap: 0.2rem;
    }
</style>
