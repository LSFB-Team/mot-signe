<script>
    import LexiconCard from "./lexicon-card.svelte"
    import LexiconJoinCard from "./lexicon-join-card.svelte";

    let {lexicons} = $props()
</script>


<div class="lexicon-grid">
    {#each lexicons as lexicon_membership}
        <LexiconCard {lexicon_membership} />
    {/each}
    <LexiconJoinCard/>
</div>

<style>
    .lexicon-grid {
        flex-grow: 1;
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(24rem, 1fr));
        justify-items: center;
        gap: 2rem;
        min-height: 24rem;
    }
</style>
