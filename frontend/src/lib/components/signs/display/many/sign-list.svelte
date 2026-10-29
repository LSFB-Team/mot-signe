<script>
  import {LexiconEntry} from '$lib/entities/lexicon-entry.js'
  import SignListItem from '$lib/components/signs/display/one/sign-list-item.svelte'
  import SignModal from '../one/sign-modal.svelte'

  /** @type {LexiconEntry[]} */
  export let entries
</script>


<table class="table table-striped">
    <thead>
    <tr>
        <th scope="col">Aperçu</th>
        <th scope="col">Mots associés</th>
        <th scope="col"></th>
    </tr>
    </thead>
    <tbody>
    {#each entries as entry}
        <SignListItem entry={entry}/>
    {/each}
    </tbody>
</table>

<SignModal/>


<style>
</style>