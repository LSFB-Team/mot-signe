<script>
    import SortingIcon from "./icons/sorting-icon.svelte";

    let {
        current_sorting = $bindable("relevance"),
        criteria = [
            { id: "relevance", name: "Pertinence" },
            { id: "lexicon", name: "Lexique" },
        ],
    } = $props();
</script>

<div class="sign-filter">
    <span class="sign-filter_icon">
        <SortingIcon /> Tri
    </span>
    <select
        class="form-select"
        aria-label="Critère de tri"
        bind:value={current_sorting}
    >
        {#each criteria as criterion}
            <option
                value={criterion.id}
                selected={criterion.id === current_sorting}
                >{criterion.name}</option
            >
        {/each}
    </select>
</div>

<style>
    .sign-filter_icon {
        display: flex;
        align-items: center;
        font-size: 1.6rem;
        padding: 0 1rem 0 0;
    }

    .sign-filter {
        display: flex;
        font-size: 1.6rem;
        max-width: 20rem;
    }
</style>
