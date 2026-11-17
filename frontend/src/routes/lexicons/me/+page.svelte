<script>
    import LexiconSearchMenu from "$lib/components/lexicon-search-menu.svelte";
    import LexiconGrid from "$lib/components/lexicon-grid.svelte";
    import { onMount } from "svelte";
    import TaskStatus from "$lib/components/feedback/task-status.svelte";
    import { get_lexicons } from "$lib/services/lexicons.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /**
     * @typedef {object} FilterOptions Configuration object for filtering lexicons.
     * @property {string} text="" - The text used for searching or filtering. Defaults to an empty string.
     * @property {boolean} public - Flag to indicate if public lexicons should be included. Defaults to false.
     * @property {boolean} private - Flag to indicate if private lexicons should be included. Defaults to false.
     * @property {boolean} contributed - Flag to indicate if contributed lexicons should be included. Defaults to false.
     * @property {boolean} admin - Flag to indicate if admin-specific lexicons should be included. Defaults to false.
     */

    /**
     * @type {FilterOptions} Bindable filter options.
     * @default {{ text: "", public: false, private: false, contributed: false, admin: false }}
     */
    let filters = $state({
        text: "",
        public: false,
        private: false,
        contributed: false,
        admin: false,
    });

    /** Loading of the lexicons of the user: its errors are shown on the page. */
    const lexicons_loading = new AsyncTask(get_lexicons, { report: false });

    /**
     * @typedef {import('$lib/entities/lexicon.js').LexiconMembership} LexiconMembership
     * @type {LexiconMembership[]}
     */
    let lexicons = $derived(lexicons_loading.result ?? []);

    onMount(() => {
        lexicons_loading.run();
    });

    let shown_lexicons = $derived.by(() => {
        let filtered_lexicons = [...lexicons];
        if (filters.text.length > 0) {
            filtered_lexicons = filtered_lexicons.filter((lex) =>
                lex.lexicon.name
                    .toLowerCase()
                    .includes(filters.text.toLowerCase()),
            );
        }
        if (filters.public) {
            filtered_lexicons = filtered_lexicons.filter(
                (lex) => lex.lexicon.is_public,
            );
        }
        if (filters.private) {
            filtered_lexicons = filtered_lexicons.filter(
                (lex) => !lex.lexicon.is_public,
            );
        }
        if (filters.contributed) {
            // TODO: implement this later
        }
        if (filters.admin) {
            filtered_lexicons = filtered_lexicons.filter((lex) => lex.is_admin);
        }
        return filtered_lexicons;
    });
</script>

<div class="lexicons-page">
    <LexiconSearchMenu bind:filters />
    <div class="lexicons-page_content">
        <TaskStatus
            task={lexicons_loading}
            loading_text="Chargement de vos lexiques..."
            on_retry={() => lexicons_loading.run()}
        />
        <LexiconGrid lexicons={shown_lexicons} />
    </div>
</div>

<style>
    .lexicons-page {
        min-height: 100%;
        flex-grow: 1;
        display: flex;
        gap: 2rem;
    }

    .lexicons-page_content {
        flex-grow: 1;
    }
</style>
