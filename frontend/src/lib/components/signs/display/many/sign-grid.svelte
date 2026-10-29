<script>
  import {LexiconEntry} from '$lib/entities/lexicon-entry.js'
  import SignCard from '$lib/components/signs/display/one/sign-card.svelte'
  import SignModal from '../one/sign-modal.svelte'

  /** @type {LexiconEntry[]} */
  export let entries
</script>

<div>
    {#each entries as entry}
        <SignCard entry={entry}/>
    {/each}
</div>

<SignModal/>

<style>
    div {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr));
        justify-content: space-evenly;
        align-items: start;
        gap: 2rem;
        min-height: 24rem;
    }
</style>
