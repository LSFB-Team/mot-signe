<script>
    import {fly} from 'svelte/transition'
    import SignPreview from '../sign-preview.svelte'
    import TranslationWordTags from '../words/translation-word-tags.svelte'
    import InfoTag from './info-tag.svelte'
    import Button from '../interaction/button.svelte'
    import {FRONTEND_URL} from '../../services/urls.js'

    /** @type {{entry: import('../../entities/lexical_entry.js').LexicalEntry, origin: string}} */
    let {entry, origin = 'right'} = $props()
    let start_x = $derived(origin === 'right' ? 400 : -400)
</script>

<div class="mosi-translation"
     in:fly={{x: start_x, duration: 500}}
     out:fly={{x: -start_x, duration: 500}}
>

    <div class="mosi-translation-preview">
        <SignPreview {entry}/>
    </div>

    <TranslationWordTags words={entry.words} editable={false}/>

    <div class="mosi-info">
        <div>
            <h4>
                Source :
                {#each entry.lexicons as entry_to_lexicon}
                    <InfoTag>{entry_to_lexicon.lexicon.name}</InfoTag>
                {/each}
            </h4>
            {#if entry.author}
                <h4>
                    Auteur :
                    <InfoTag>{entry.author.username}</InfoTag>
                </h4>
            {/if}
        </div>
        <div>
            <a href="{FRONTEND_URL}/signs/{entry.id}" target="_blank">
                <Button>Voir dans le lexique</Button>
            </a>
        </div>
    </div>

</div>


<style>
    .mosi-translation {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
    }

    .mosi-translation-preview {
        max-width: 80%;
    }

    .mosi-info {
        display: flex;
        justify-content: space-between;
    }

    .mosi-info > div {
        display: flex;
        flex-direction: column;
        gap: .5em;
    }
</style>