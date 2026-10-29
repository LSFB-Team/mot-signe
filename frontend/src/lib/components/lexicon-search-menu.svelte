<script>
    import SideMenu from "$lib/components/navigation/side-menu.svelte";

    /**
     * @typedef {object} FilterOptions Configuration object for filtering lexicons.
     * @property {string} [text=""] - The text used for searching or filtering. Defaults to an empty string.
     * @property {boolean} [public=false] - Flag to indicate if public lexicons should be included. Defaults to false.
     * @property {boolean} [private=false] - Flag to indicate if private lexicons should be included. Defaults to false.
     * @property {boolean} [contributed=false] - Flag to indicate if contributed lexicons should be included. Defaults to false.
     * @property {boolean} [admin=false] - Flag to indicate if admin-specific lexicons should be included. Defaults to false.
     */

    /**
     * @type {{filters: FilterOptions}} Bindable filter options.
     * @default {{filters: { text: "", public: false, private: false, contributed: false, admin: false }}}
     */
    let {
        filters = $bindable({
            text: "",
            public: false,
            private: false,
            contributed: false,
            admin: false,
        }),
    } = $props();

    const criteria = [
        { label: "Seulement publiques", id: "public" },
        { label: "Seulement privés", id: "private" },
        { label: "Seulement auxquels j'ai contribué", id: "contributed" },
        {
            label: "Seulement ceux dans lesquels je suis administrateur",
            id: "admin",
        },
    ];
</script>

<SideMenu>
    <form class="lexicon-search" onsubmit={(event) => event.preventDefault()}>
        <div class="form-group">
            <input
                bind:value={filters.text}
                class="lexicon-search_search-field"
                id="lexicon-search_search-field"
                name="lexicon-search_search-field"
                type="text"
            />
        </div>

        <hr />

        <div class="lexicon-search_actions">
            <a
                class="btn btn-secondary btn-lg"
                href="/lexicons/create"
                role="button">Créer un lexique</a
            >
            <a
                class="btn btn-secondary btn-lg"
                href="/lexicons/join"
                role="button">Rejoindre un lexique</a
            >
        </div>

        <hr />

        <div class="lexicon-search_filters">
            <h4>Afficher les lexiques :</h4>
            {#each criteria as criterion}
                <div class="form-check">
                    <label
                        class="form-check-label"
                        for="lexicon-search_{criterion.id}-filter"
                    >
                        {criterion.label}
                    </label>
                    <input
                        class="form-check-input"
                        type="checkbox"
                        name="lexicon-search_{criterion.id}-filter"
                        id="lexicon-search_{criterion.id}-filter"
                        bind:checked={filters[criterion.id]}
                    />
                </div>
            {/each}
        </div>
    </form>
</SideMenu>

<style>
    .lexicon-search {
        padding: 0 0.5rem;
        min-height: 100%;
        isolation: isolate;
        z-index: 100;
    }

    .lexicon-search_search-field {
        width: 100%;
        margin: 1rem 0;
        padding: 0.3rem 0.8rem;
        border: 0.15rem solid var(--mosi-background);
        border-radius: 0.8rem;
    }

    .lexicon-search_actions {
        display: flex;
        justify-content: space-evenly;
        padding: 1rem;
        gap: 1rem;
    }

    .lexicon-search_filters {
        display: flex;
        flex-direction: column;
        gap: 1rem;
        padding: 1rem 0 1rem 2rem;
    }

    .lexicon-search_filters input {
        font-size: 2rem;
    }
</style>
