<script>
    import { user as current_user } from "$lib/stores/user.js";
    import { goto } from "$app/navigation";

    /**
     * @typedef {import('$lib/entities/lexicon.js').Lexicon} Lexicon
     */

    /**
     * @typedef {Object} LexiconRowProps
     * @property {boolean} approved - Information about the lexicon including its status and actions.
     * @property {boolean} submited - Information about the lexicon including its status and actions.
     * @property {boolean} rejected_by_admin - Whether the lexicon was rejected by the admin.
     * @property {Lexicon} lexicon
     * @property {(lexicon_id: string) => Promise<void>} on_unshare - Callback function when an unshare action is triggered
     * @property {(lexicon_id: string) => Promise<void>} on_share - Callback function when a share action is triggered
     */

    /** @type {LexiconRowProps} */
    let {
        approved,
        rejected_by_admin,
        submited,
        lexicon,
        on_unshare,
        on_share,
    } = $props();
</script>

<tr class="sharing_row">
    <td
        ><button
            class="btn btn-outline-secondary btn-sm"
            onclick={() => goto(`/lexicons/${lexicon.id}`)}
            >{lexicon.name}</button
        ></td
    >
    <td>
        {#if submited}
            {#if rejected_by_admin}
                <span class="badge bg-danger">Refusé par l'administrateur</span>
            {:else if approved}
                <span class="badge bg-success">Approuvé</span>
            {:else if !approved && !rejected_by_admin}
                <span class="badge bg-info">En attente de validation</span>
            {/if}
        {:else}
            <span class="badge bg-secondary">Non partagé</span>
        {/if}
    </td>

    <td class="sharing-row_actions">
        {#if submited}
            {#if rejected_by_admin}
                <button
                    class="btn btn-outline-danger btn-sm"
                    onclick={() => on_unshare(lexicon.id)}
                    >Ne plus partager</button
                >
            {:else if approved}
                <button
                    class="btn btn-outline-danger btn-sm"
                    onclick={() => on_unshare(lexicon.id)}
                    >Ne plus partager</button
                >
            {:else if !approved && !rejected_by_admin}
                <button
                    class="btn btn-outline-danger btn-sm"
                    onclick={() => on_unshare(lexicon.id)}
                    >Ne plus partager</button
                >
            {/if}
        {:else}
            <button
                class="btn btn-outline-success btn-sm"
                onclick={() => on_share(lexicon.id)}>Partager</button
            >
        {/if}
    </td>
</tr>

<style>
    .sharing_row {
        vertical-align: middle;
    }

    .sharing-row_actions {
        display: flex;
        flex-wrap: wrap;
        gap: 0.2rem;
    }
</style>
