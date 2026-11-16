<!--
@component
Searchable, paginated list of signs. The search criteria live in the URL (see `SignSearchBar`).
Each sign can be downloaded, opened, hidden (when editable) or used as a reference for a new sign;
lexicon administrators can also approve or reject the signs waiting in their lexicon.

```svelte
<SignSearch />
<SignSearch lexicon_id={lexicon.id} />
<SignSearch my_signs />
```
-->

<script>
    import { page } from "$app/state";
    import { onMount } from "svelte";

    import {
        AddVideoIcon,
        DownloadIcon,
        HideIcon,
        InfoIcon,
        SignGroup,
        VideoAction,
        VideoDownloadDialog,
    } from "sign-language-widgets";

    import SignSearchBar from "$lib/components/signs/interaction/sign-search-bar.svelte";
    import Pagination from "$lib/components/navigation/pagination.svelte";
    import ConfirmModal from "$lib/components/navigation/confirm_modal.svelte";

    import {
        download_sign,
        get_lexicon,
        get_lexicons,
        search_lexicon_entries,
    } from "$lib/services/lexicons.service.js";
    import {
        approve_entry_in_lexicon,
        delete_lexicon_entry,
        reject_entry_in_lexicon,
    } from "$lib/services/lexicon_entries.service.js";
    import {
        add_word_to_sign,
        delete_sign_word,
        update_sign_word,
    } from "$lib/services/words.service.js";
    import { goto } from "$app/navigation";
    import { to_sign_item } from "$lib/entities/sign-item.js";

    /**
     * @typedef {import('$lib/entities/lexicon-entry.js').LexiconEntry} LexiconEntry
     * @typedef {import('$lib/entities/lexicon.js').LexiconMembership} LexiconMembership
     * @typedef {import('sign-language-widgets').SignItem} SignItem
     * @typedef {import('sign-language-widgets').MultiSelectOption} MultiSelectOption
     *
     * @typedef {Object} Props
     * @property {string} [lexicon_id] - Restricts the search to this lexicon (hides the lexicon selector).
     * @property {boolean} [my_signs=false] - If true, only the signs of the current user are searched.
     * @property {boolean} [show_sign_status=true] - If true, the search bar shows the sign status filter.
     */

    /** @type {Props} */
    let { lexicon_id, my_signs = false, show_sign_status = true } = $props();
    let show_lexicon_selector = $derived(!lexicon_id);
    /** @type {LexiconMembership | null} */
    let lexicon_membership = $state(null);

    /** @type {string} */
    let current_search = $state("");
    /** @type {number} */
    let current_page = $state(1);
    /** @type {number} */
    let nb_pages = $state(10);
    /** @type {string} */
    let current_sorting = $state("relevance");
    /** @type {string[]} */
    let current_selected_lexicons = $state([]);
    /** @type {boolean} */
    let own_only = $state(false);
    /** @type {string} */
    let sign_status = $state("all");

    /** @type {SignItem[]} */
    let signs = $state([]);
    /**
     * Ids of the signs the user can approve or reject in the current lexicon.
     * @type {Set<string>}
     */
    let approvable_sign_ids = $state.raw(new Set());
    /** @type {MultiSelectOption[]} */
    let lexicon_options = $state([]);

    /** @type {ConfirmModal | undefined} */
    let delete_sign_modal = $state();

    /** Whether the download dialog is open. */
    let download_open = $state(false);
    /**
     * Sign being downloaded (chosen before the format).
     * @type {string | undefined}
     */
    let download_sign_id = $state();

    $effect.pre(() => {
        const url_params = page.url.searchParams;
        const page_param = url_params.get("page");
        const search_param = url_params.get("search");
        const sorting_param = url_params.get("sorting");
        const lexicon_ids = url_params.getAll("lexicon");
        current_page = !!page_param ? parseInt(page_param) : 1;
        current_search =
            !!search_param && search_param.length > 0 ? search_param : "";
        current_sorting = !!sorting_param ? sorting_param : "relevance";
        if (!lexicon_id) {
            current_selected_lexicons =
                lexicon_ids?.length > 0 ? lexicon_ids : [];
        } else {
            current_selected_lexicons = [lexicon_id];
        }
        const own_only_params = url_params.get("own-only");
        own_only = own_only_params ? own_only_params === "true" : false;
        const sign_status_param = url_params.get("sign-status");
        sign_status = sign_status_param ? sign_status_param : "all";

        if (my_signs) {
            current_selected_lexicons = [];
            own_only = true;
        }
    });

    $effect(() => {
        if (!lexicon_id) {
            update_entries();
        } else if (lexicon_membership) {
            update_entries();
        }
    });

    onMount(() => {
        if (show_lexicon_selector) {
            get_lexicons()
                .then((lexicon_memberships) => {
                    lexicon_options = lexicon_memberships.map(
                        /** @param {LexiconMembership} lex_mem */
                        (lex_mem) => ({
                            id: lex_mem.lexicon.id,
                            name: lex_mem.lexicon.name,
                            selected: true,
                        }),
                    );
                })
                .catch();
        }

        if (lexicon_id) {
            get_lexicon(lexicon_id)
                .then(
                    (fetched_lexicon) => (lexicon_membership = fetched_lexicon),
                )
                .catch();
        }
    });

    /**
     * Runs the search with the current criteria and refreshes the displayed signs.
     */
    function update_entries() {
        search_lexicon_entries({
            search: current_search,
            page: current_page,
            sorting: current_sorting,
            lexicon_ids: [...current_selected_lexicons],
            own_only: own_only,
            sign_status: sign_status,
        }).then(
            /**
             * @param {{total_pages: number, entries: LexiconEntry[]}} options
             */
            ({ total_pages, entries }) => {
                nb_pages = total_pages;
                /** @type {Set<string>} */
                const approvable_ids = new Set();
                signs = entries.map((entry) => {
                    let can_approve = false;
                    if (lexicon_id && !!lexicon_membership) {
                        const is_entry_approved = entry.lexicons.find(
                            (lex_mem) => lex_mem.lexicon.id === lexicon_id,
                        ).approved;
                        can_approve =
                            lexicon_membership.is_admin && !is_entry_approved;
                    }
                    if (can_approve) {
                        approvable_ids.add(entry.id);
                    }
                    return to_sign_item(entry, { highlighted: can_approve });
                });
                approvable_sign_ids = approvable_ids;
            },
        );
    }

    /**
     * Opens the download dialog for a sign: the format is chosen there.
     *
     * @param {string} sign_id - Id of the sign to download.
     */
    function ask_sign_download(sign_id) {
        download_sign_id = sign_id;
        download_open = true;
    }

    /**
     * Downloads the sign chosen with `ask_sign_download`.
     *
     * @param {string} extension - Chosen format (gif, webp, mp4 or webm).
     */
    function handle_sign_download(extension) {
        if (!download_sign_id) {
            return;
        }
        download_sign(download_sign_id, extension).then().catch();
    }

    /**
     * Opens the page of a sign.
     *
     * @param {string} sign_id
     */
    function handle_sign_info(sign_id) {
        goto(`/signs/${sign_id}`);
    }

    /**
     * Deletes a sign, after a confirmation.
     *
     * @param {string} sign_id
     */
    function handle_hide_sign(sign_id) {
        if (delete_sign_modal) {
            delete_sign_modal.open_modal(
                "Supprimer le signe",
                "Êtes-vous certain de vouloir supprimer ce signe ?",
                () => {
                    delete_lexicon_entry(sign_id)
                        .then(() => {
                            update_entries();
                        })
                        .catch();
                },
            );
        }
    }

    /**
     * Opens the creation form with a sign as reference.
     *
     * @param {string} sign_id
     */
    function handle_sign_add_from(sign_id) {
        goto(`/signs/new?reference_id=${sign_id}`);
    }

    /**
     * Adds a word to a sign.
     *
     * @param {SignItem} sign - Sign receiving the word.
     * @param {string} text - Text of the new word.
     */
    function handle_word_added(sign, text) {
        add_word_to_sign(sign.id, text)
            .then(() => update_entries())
            .catch();
    }

    /**
     * Renames a word of a sign.
     *
     * @param {SignItem} sign - Sign owning the word.
     * @param {string} word_id - Id of the edited word.
     * @param {string} text - New text of the word.
     */
    function handle_word_updated(sign, word_id, text) {
        update_sign_word(sign.id, word_id, text)
            .then(() => update_entries())
            .catch();
    }

    /**
     * Removes a word from a sign.
     *
     * @param {SignItem} sign - Sign owning the word.
     * @param {string} word_id - Id of the deleted word.
     */
    function handle_word_deleted(sign, word_id) {
        delete_sign_word(sign.id, word_id)
            .then(() => update_entries())
            .catch();
    }

    /**
     * Approves a sign waiting in the current lexicon.
     *
     * @param {string} sign_id
     */
    function handle_approve_sign(sign_id) {
        if (!lexicon_membership) {
            return;
        }
        approve_entry_in_lexicon(sign_id, lexicon_membership.lexicon.id).then(
            () => update_entries(),
        );
    }

    /**
     * Rejects a sign waiting in the current lexicon.
     *
     * @param {string} sign_id
     */
    function handle_reject_sign(sign_id) {
        if (!lexicon_membership) {
            return;
        }
        reject_entry_in_lexicon(sign_id, lexicon_membership.lexicon.id).then(
            () => update_entries(),
        );
    }
</script>

{#if my_signs}
    <SignSearchBar
        search_input={current_search}
        show_lexicon_selector={false}
        show_sign_status={false}
        show_own_only_checkbox={false}
        own_signs_only={true}
    />
{:else}
    <SignSearchBar
        bind:lexicons={lexicon_options}
        own_signs_only={own_only}
        search_input={current_search}
        {show_sign_status}
        {show_lexicon_selector}
        {sign_status}
        sorting_criterion={current_sorting}
    />
{/if}

<div class="search-results">
    <SignGroup
        {signs}
        on_word_added={handle_word_added}
        on_word_updated={handle_word_updated}
        on_word_deleted={handle_word_deleted}
    >
        {#snippet video_actions_left(sign)}
            {#if sign.editable}
                <VideoAction
                    label="Supprimer"
                    onclick={() => handle_hide_sign(sign.id)}
                >
                    <HideIcon />
                </VideoAction>
            {/if}
            <VideoAction
                label="Ajouter un signe à partir de celui-ci"
                onclick={() => handle_sign_add_from(sign.id)}
            >
                <AddVideoIcon />
            </VideoAction>
        {/snippet}
        {#snippet video_actions_right(sign)}
            <VideoAction
                label="Télécharger"
                onclick={() => ask_sign_download(sign.id)}
            >
                <DownloadIcon />
            </VideoAction>
            <VideoAction
                label="Informations"
                onclick={() => handle_sign_info(sign.id)}
            >
                <InfoIcon />
            </VideoAction>
        {/snippet}
        {#snippet actions(sign)}
            {#if approvable_sign_ids.has(sign.id)}
                <div class="approval-actions">
                    <button
                        type="button"
                        class="btn btn-outline-success"
                        title="Approuver"
                        onclick={() => handle_approve_sign(sign.id)}
                    >
                        &#10004; <span>Approuver</span></button
                    >
                    <button
                        type="button"
                        class="btn btn-outline-danger"
                        title="Rejeter"
                        onclick={() => handle_reject_sign(sign.id)}
                    >
                        &#10006; <span>Rejeter</span></button
                    >
                </div>
            {/if}
        {/snippet}
    </SignGroup>

    {#if signs.length === 0}
        <div class="no-sign-alert text-center">
            <h3>Aucun signe n'a été trouvé pour cette recherche...</h3>
            <h3>Peut-être voulez-vous le rajouter vous-même ?</h3>
            <a href="/signs/new">
                <button class="btn btn-outline-primary btn-lg mt-4">Créer un signe</button>
            </a>
        </div>
    {/if}
</div>

{#if signs.length > 0}
    <Pagination {current_page} {nb_pages} />
{/if}

<ConfirmModal bind:this={delete_sign_modal} />

<VideoDownloadDialog
    bind:open={download_open}
    on_download={handle_sign_download}
/>

<style>
    .approval-actions {
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
        padding: 0.5rem;
    }

    .approval-actions > button > span {
        display: none;
    }

    @media (min-width: 1400px) {
        .approval-actions > button {
            min-width: 12rem;
        }

        .approval-actions > button > span {
            display: inline;
        }
    }

    .search-results {
        min-height: 50rem;
    }
</style>
