<script>
  import SignGrid from './sign-grid.svelte'
  import SignList from './sign-list.svelte'
  import {LexiconEntry} from '$lib/entities/lexicon-entry.js'

  /** @type {LexiconEntry[]} */
  export let entries = []

  let mode = 'grid'
</script>

<div class="sign-group-actions">
    {#if mode === 'grid'}
        <button class="btn btn-link" on:click={() => (mode = 'list')} aria-label="List view">
            <i class="bi bi-list-task fs-2"></i>
        </button>
    {:else}
        <button class="btn btn-link" on:click={() => (mode = 'grid')} aria-label="Grid view">
            <i class="bi bi-grid fs-2"></i>
        </button>
    {/if}
</div>

{#if mode === 'grid'}
    <SignGrid bind:entries={entries}/>
{:else}
    <SignList bind:entries={entries}/>
{/if}


<style>
    .sign-group-actions {
        display: flex;
        flex-direction: row-reverse;
        margin: .5rem 2rem 1rem 2rem;
    }
</style>
