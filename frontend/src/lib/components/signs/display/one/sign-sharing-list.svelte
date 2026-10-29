<script>
    import { onMount } from "svelte";
    import SignSharingRow from "./sign-sharing-row.svelte";
    import { get_lexicons } from "$lib/services/lexicons.service.js";
    import {
        share_entry_in_lexicon,
        unshare_entry_in_lexicon,
    } from "$lib/services/lexicon_entries.service.js";

    /**
     * @typedef {import('$lib/entities/lexicon.js').Lexicon} Lexicon
     */

    /**
     * @typedef {Object} LexiconListProps
     * @property {string} sign_id - id of the current sign
     * @property {Lexicon[]} lexicons
     * @property {() => void} on_unshare - Callback function when an unshare action is triggered
     * @property {() => void} on_share - Callback function when a share action is triggered
     */

    /** @type {LexiconListProps} */
    let { sign_id, lexicons, on_unshare, on_share } = $props();

    onMount(() => {
        update_lexicons();
    });

    let all_lexicons = $derived.by(() => {
        update_lexicons();
    });

    function update_lexicons() {
        let existing_lexicons = lexicons;
        let lexicons_id = lexicons.map((lexicon) => lexicon.lexicon.id);

        get_lexicons().then((fetched_lexicons) => {
            let filtered_lexicons = fetched_lexicons.filter((lexicon) => {
                if (lexicons_id.includes(lexicon.lexicon.id)) {
                    return false;
                }
                if (lexicon.lexicon.is_public && !lexicon.is_admin) {
                    return false;
                }
                return true;
            });

            let processed = filtered_lexicons.map((lexicon) => ({
                approved: false,
                rejected_by_admin: false,
                submited: false,
                lexicon: lexicon.lexicon,
            }));

            existing_lexicons = existing_lexicons.map((lexicon) => ({
                approved: lexicon.approved,
                rejected_by_admin: lexicon.rejected_by_admin,
                submited: true,
                lexicon: lexicon.lexicon,
            }));

            all_lexicons = [...existing_lexicons, ...processed];
        });
    }

    /**
     * @param {string} lexicon_id
     */
    async function handle_unshare(lexicon_id) {
        unshare_entry_in_lexicon(sign_id, lexicon_id)
            .then(() => {
                on_unshare();
                update_lexicons();
            })
            .catch((error) => {
                console.error("Error unsharing lexicon: ", error);
            });
    }

    /**
     * @param {string} lexicon_id
     */
    async function handle_share(lexicon_id) {
        share_entry_in_lexicon(sign_id, lexicon_id)
            .then(() => {
                on_share();
                update_lexicons();
            })
            .catch((error) => {
                console.error("Error unsharing lexicon: ", error);
            });
    }
    //TODO see why there is a lag iun the update of the sign rows
</script>

<section>
    <table class="sharing-list table table-striped">
        <thead>
            <tr>
                <th scope="col">Lexique</th>
                <th scope="col">Status du partage</th>
                <th scope="col">Actions</th>
            </tr>
        </thead>
        <tbody>
            {#each all_lexicons as lexicon}
                <SignSharingRow
                    {...lexicon}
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
