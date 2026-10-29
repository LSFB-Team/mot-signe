<script>
    import { page } from "$app/state";
    import { goto } from "$app/navigation";

    import { MultiSelectField } from "sign-language-widgets";

    import { user as current_user } from "$lib/stores/user.js";
    import SignSorting from "$lib/components/sign-sorting.svelte";
    import SignStatus from "./sign-status.svelte";
    import SignOnlyAuthorCheckbox from "./sign-only-author-checkbox.svelte";

    /**
     * @typedef {Object} SignSearchBarOptions
     * @property {string} search_input - Value of the search field.
     * @property {boolean} [show_lexicon_selector=true] - If true, show the lexicon selector in the search bar.
     * @property {boolean} [show_sign_status=true] - If true, show the sign status selector in the search bar.
     * @property {boolean} [show_own_only_checkbox=true] - If true, show the own signs only switch.
     * @property {{id: string, name: string, selected: boolean}[]} [lexicons=[]] - Lexicons to filter on.
     * @property {string} [sorting_criterion='relevance'] - Criterion used to sort the signs.
     * @property {string} [sign_status='approved'] - If pending, only shows pending signs.
     * @property {boolean} [own_signs_only=false] - If true, only shows own signs.
     */

    /** @type {SignSearchBarOptions} */
    let {
        search_input,
        show_lexicon_selector = true,
        show_sign_status = true,
        show_own_only_checkbox = true,
        lexicons = $bindable([]),
        sorting_criterion = "relevance",
        sign_status = "validated",
        own_signs_only = false,
    } = $props();

    let all_lexicons_selected = $derived(lexicons.every((lex) => lex.selected));

    /**
     * @param {SubmitEvent} event
     */
    function on_submit(event) {
        event.preventDefault();
        change_search(search_input);
    }

    /**
     * @param {string} new_search
     */
    function change_search(new_search) {
        const current_url_params = page.url.searchParams;
        const url_params = new URLSearchParams(current_url_params);
        url_params.delete("page");
        url_params.set("search", new_search);
        url_params.delete("search", "");
        url_params.set("sorting", sorting_criterion);
        url_params.delete("sorting", "relevance");
        url_params.delete("lexicon");
        if (!all_lexicons_selected) {
            for (let lex_id of lexicons
                .filter((lex) => lex.selected)
                .map((lex) => lex.id)) {
                url_params.append("lexicon", lex_id);
            }
        }
        url_params.set("sign-status", sign_status);
        url_params.delete("sign-status", "validated");
        url_params.set("own-only", own_signs_only ? "true" : "false");
        url_params.delete("own-only", "false");
        goto(`?${url_params.toString()}`);
    }

    $effect(() => {
        search_input = search_input
        lexicons = lexicons
        sorting_criterion = sorting_criterion
        sign_status = sign_status
        own_signs_only = own_signs_only
        const timer_id = setTimeout(() => {
            change_search(search_input)
        }, 1000)
        return () => {
            clearTimeout(timer_id)
        }
    })
</script>

<form id="search-form" onsubmit={on_submit}>
    <div class="main-search">
        <div class="input-group">
            <input
                aria-label="Search"
                bind:value={search_input}
                class="form-control"
                id="search"
                name="search"
                placeholder="Entrez un mot..."
                type="text"
            />
            <button
                aria-label="Clear search"
                class="btn btn-outline-primary"
                id="clear-search-btn"
                onclick={() => change_search("")}
                title="Supprimer ma recherche"
                type="button"
            >
                <i class="bi bi-x-lg"></i>
            </button>
        </div>

        <button class="btn btn-outline-primary" type="submit">Rechercher</button
        >
    </div>

    <div class="advanced-search">
        {#if show_lexicon_selector}
            <MultiSelectField
                bind:options={lexicons}
                default_text="Tous les lexiques"
                id="lexicons-filter"
                search_placeholder="Nom d'un lexique..."
            />
        {/if}
        <SignSorting bind:current_sorting={sorting_criterion} />
        {#if show_sign_status}
            <SignStatus bind:current_selection={sign_status} />
        {/if}
        {#if show_own_only_checkbox && !!$current_user}
            <SignOnlyAuthorCheckbox bind:only_author_signs={own_signs_only} />
        {/if}
    </div>
</form>

<style>
    #search-form {
        padding: 1rem;
    }

    .main-search {
        display: flex;
        gap: 1rem;
    }

    .advanced-search {
        display: flex;
        flex-wrap: wrap;
        gap: 2rem;
        margin-top: 0.5rem;
        align-items: center;
    }
</style>
