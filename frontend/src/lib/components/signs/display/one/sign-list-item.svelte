<script>
    import {LexiconEntry} from '$lib/entities/lexicon-entry.js'
    import SignPreview from './sign-preview.svelte'
    import SignWord from '../../words/sign-word.svelte'

    /** @type {LexiconEntry} */
    export let entry
</script>

<tr>
    <td>
        <SignPreview {entry}/>
    </td>
    <td>
        <div class="sign-words">
            {#each entry.words as word}
                <SignWord {word}/>
            {/each}
        </div>
    </td>
    <td>
    </td>
</tr>


<style>
    .sign-words {
        display: flex;
        gap: 0.4rem;
        flex-wrap: wrap;
    }
</style>
