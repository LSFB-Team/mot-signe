<!--
@component
Table of the lexicons a sign can be shared in: the lexicons it is already shared in (with the sharing status),
then the other lexicons of the user where they can share it. Failures are notified.

```svelte
<SignSharingList {sign_id} lexicons={sign.lexicons} on_share={refresh} on_unshare={refresh} />
```
-->

<script>
    import { onMount } from "svelte";
    import { SvelteSet } from "svelte/reactivity";
    import SignSharingRow from "./sign-sharing-row.svelte";
    import TaskStatus from "$lib/components/feedback/task-status.svelte";
    import { get_lexicons } from "$lib/services/lexicons.service.js";
    import {
        share_entry_in_lexicon,
        unshare_entry_in_lexicon,
    } from "$lib/services/lexicon_entries.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import { report_error } from "$lib/errors/report-error.js";

    /**
     * @typedef {import('$lib/entities/lexicon-entry.js').LexiconSharing} LexiconSharing
     *
     * @typedef {Object} Props
     * @property {string} sign_id - Id of the current sign.
     * @property {LexiconSharing[]} lexicons - Lexicons the sign is shared in.
     * @property {() => void} on_unshare - Called once the sign is removed from a lexicon.
     * @property {() => void} on_share - Called once the sign is shared in a lexicon.
     */

    /** @type {Props} */
    let { sign_id, lexicons, on_unshare, on_share } = $props();

    /** Lexicons of the user: the ones where the sign isn't shared yet are proposed. */
    const user_lexicons = new AsyncTask(get_lexicons, { report: false });

    /** Ids of the lexicons whose sharing is being changed. */
    const pending_lexicon_ids = new SvelteSet();

    /** Rows of the table: the current sharings first, then the lexicons where the sign can be shared. */
    let rows = $derived.by(() => {
        const shared_ids = new Set(lexicons.map(({ lexicon }) => lexicon.id));
        const shared = lexicons.map(({ approved, rejected_by_admin, lexicon }) => ({
            approved,
            rejected_by_admin,
            submited: true,
            lexicon,
        }));
        const shareable = (user_lexicons.result ?? [])
            .filter(
                ({ lexicon, is_admin }) =>
                    !shared_ids.has(lexicon.id) &&
                    (!lexicon.is_public || is_admin),
            )
            .map(({ lexicon }) => ({
                approved: false,
                rejected_by_admin: false,
                submited: false,
                lexicon,
            }));
        return [...shared, ...shareable];
    });

    onMount(() => {
        user_lexicons.run();
    });

    /**
     * Changes the sharing of the sign in a lexicon; failures are notified.
     *
     * @param {string} lexicon_id
     * @param {(sign_id: string, lexicon_id: string) => Promise<unknown>} action - Service sharing or unsharing the sign.
     * @param {() => void} on_done - Called on success.
     */
    async function change_sharing(lexicon_id, action, on_done) {
        pending_lexicon_ids.add(lexicon_id);
        try {
            await action(sign_id, lexicon_id);
            on_done();
        } catch (error) {
            report_error(error);
        } finally {
            pending_lexicon_ids.delete(lexicon_id);
        }
    }

    /**
     * @param {string} lexicon_id - Lexicon the sign is removed from.
     */
    function handle_unshare(lexicon_id) {
        change_sharing(lexicon_id, unshare_entry_in_lexicon, on_unshare);
    }

    /**
     * @param {string} lexicon_id - Lexicon the sign is shared in.
     */
    function handle_share(lexicon_id) {
        change_sharing(lexicon_id, share_entry_in_lexicon, on_share);
    }
</script>

<section>
    <TaskStatus
        task={user_lexicons}
        loading_text="Chargement de vos lexiques..."
        on_retry={() => user_lexicons.run()}
    />
    <table class="sharing-list table table-striped">
        <thead>
            <tr>
                <th scope="col">Lexique</th>
                <th scope="col">Status du partage</th>
                <th scope="col">Actions</th>
            </tr>
        </thead>
        <tbody>
            {#each rows as row (row.lexicon.id)}
                <SignSharingRow
                    {...row}
                    pending={pending_lexicon_ids.has(row.lexicon.id)}
                    on_share={handle_share}
                    on_unshare={handle_unshare}
                ></SignSharingRow>
            {/each}
        </tbody>
    </table>
</section>

<style>
    @media (max-width: 992px) {
        .sharing-list {
            font-size: 1.2rem;
        }

        .sharing-list :global(.btn) {
            --bs-btn-font-size: 1rem;
        }
    }
</style>
