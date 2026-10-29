<script>
    import {LexiconEntry} from '$lib/entities/lexicon-entry.js'
    import SignPreview from './sign-preview.svelte';
    import SignWord from '../../words/sign-word.svelte'

    /** @type {LexiconEntry} */
    export let entry
</script>


<div class="card sign-card">
    <SignPreview {entry}/>

    <div class="card-body p-2">
        <div class="sign-words">
            {#each entry.words as word}
                <SignWord {word}/>
            {/each}
        </div>
    </div>
</div>


<style>
    .sign-card {
        width: 16rem;
        overflow: hidden;
        transition: width 0.5s;
    }

    .sign-words {
        display: flex;
        gap: 0.2rem;
        flex-wrap: wrap;
    }
</style>
