<script>
    import { page } from "$app/state";
    import { onMount } from "svelte";

    import { SignGroup } from "sign-language-widgets";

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

    /**
     * @typedef {import('$lib/entities/lexicon-entry.js').LexiconEntry} LexiconEntry
     * @typedef {import('$lib/entities/lexicon.js').LexiconMembership} LexiconMembership
     */

    /** @type {{lexicon_id?: string, my_signs?: boolean, show_sign_status?: boolean, with_actions?: boolean}} */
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

    /** @type {{id: string, url: string, mime_type: string, words: string[]}[]} */
    let signs = $state([]);
    /** @type {{id: string, name: string, selected: boolean}[]} */
    let lexicon_options = $state([]);

    let delete_sign_modal = $state();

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
                signs = entries.map((entry) => {
                    let can_approve = false;
                    if (lexicon_id && !!lexicon_membership) {
                        const is_entry_approved = entry.lexicons.find(
                            (lex_mem) => lex_mem.lexicon.id === lexicon_id,
                        ).approved;
                        can_approve =
                            lexicon_membership.is_admin && !is_entry_approved;
                    }
                    return {
                        id: entry.id,
                        url: entry.url,
                        mime_type: entry.mime_type,
                        words: entry.words,
                        editable: entry.editable,
                        with_actions: can_approve,
                        highlighted: can_approve,
                    };
                });
            },
        );
    }

    /**
     * @param {string} sign_id
     * @param {string} extension
     */
    function handle_sign_download(sign_id, extension) {
        download_sign(sign_id, extension).then().catch();
    }

    /**
     * @param {string} sign_id
     */
    function handle_sign_info(sign_id) {
        goto(`/signs/${sign_id}`);
    }

    /**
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
     * @param {string} sign_id
     */
    function handle_sign_add_from(sign_id) {
        goto(`/signs/new?reference_id=${sign_id}`);
    }

    /**
     * @param {string} sign_id
     * @param {string} new_word
     */
    function handle_new_word(sign_id, new_word) {
        add_word_to_sign(sign_id, new_word)
            .then(() => update_entries())
            .catch();
    }

    /**
     * @param {string} sign_id
     * @param {string} word_id
     * @param {string} new_word
     */
    function handle_word_update(sign_id, word_id, new_word) {
        update_sign_word(sign_id, word_id, new_word)
            .then(() => update_entries())
            .catch();
    }

    /**
     * @param {string} sign_id
     * @param {string} word_id
     */
    function handle_word_deletion(sign_id, word_id) {
        delete_sign_word(sign_id, word_id)
            .then(() => update_entries())
            .catch();
    }

    /** @param {string} sign_id */
    function handle_approve_sign(sign_id) {
        if (!lexicon_membership) {
            return;
        }
        approve_entry_in_lexicon(sign_id, lexicon_membership.lexicon.id).then(
            () => update_entries(),
        );
    }

    /** @param {string} sign_id */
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

{#snippet compact_actions(sign_id)}
    <div class="approval-compact-actions">
        <button
            class="btn btn-sm btn-outline-success"
            title="Approuver"
            onclick={() => handle_approve_sign(sign_id)}
        >
            &#10004;
        </button>
        <button
            class="btn btn-sm btn-outline-danger"
            title="Rejeter"
            onclick={() => handle_reject_sign(sign_id)}
        >
            &#10006;
        </button>
    </div>
{/snippet}

{#snippet actions(sign_id)}
    <div class="approval-actions">
        <button
            class="btn btn btn-outline-success"
            title="Approuver"
            onclick={() => handle_approve_sign(sign_id)}
        >
            &#10004; <span>Approuver</span></button
        >
        <button
            class="btn btn btn-outline-danger"
            title="Rejeter"
            onclick={() => handle_reject_sign(sign_id)}
        >
            &#10006; <span>Rejeter</span></button
        >
    </div>
{/snippet}

<div class="search-results">
    <SignGroup
            on_add_from_sign={handle_sign_add_from}
            on_hide_sign={handle_hide_sign}
            on_new_word={handle_new_word}
            on_sign_download={handle_sign_download}
            on_sign_info={handle_sign_info}
            on_updated_word={handle_word_update}
            on_deleted_word={handle_word_deletion}
            {compact_actions}
            {actions}
            {signs}
    />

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

<style>
    .approval-compact-actions {
        padding: 0 0.5rem;
    }

    .approval-compact-actions > button {
        width: 2.4rem;
        height: 2.4rem;
        font-size: 1.4rem;
    }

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
