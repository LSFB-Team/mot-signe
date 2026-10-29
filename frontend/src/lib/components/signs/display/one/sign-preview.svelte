<script>
    import {onMount} from 'svelte'
    import {LexiconEntry} from '$lib/entities/lexicon-entry.js'
    import SignActions from '../../interaction/sign-actions.svelte'

    /** @type {{entry: LexiconEntry}} */
    let {entry} = $props()
    /** @type {HTMLVideoElement | HTMLImageElement | null} */
    let media_elem = $state(null)
    /** @type {string} */
    let media_state = $state('loading')
    // TODO: add loading icon

    onMount(() => {
        if (media_elem) {
            media_elem.addEventListener('error', () => {
                media_state = 'error'
            })
            media_elem.addEventListener('canplay', () => {
                media_state = 'ok'
            })
            media_elem.addEventListener('load', () => {
                media_state = 'ok'
            })
        }
    })
</script>


<div class="sign-preview">
    {#if entry.extension === 'gif'}
        <img src={entry.url} alt="Aperçu du signe" loading="lazy" bind:this={media_elem}>
    {:else}
        <video src={entry.url} autoplay muted loop playsinline preload="metadata" bind:this={media_elem}></video>
    {/if}
    <SignActions/>
</div>


<style>
    .sign-preview {
        position: relative;
        width: 100%;
        height: 100%;
        max-width: 30rem;
    }

    img, video {
        display: block;
        aspect-ratio: 16/9;
        width: 100%;
        height: 100%;
        object-fit: contain;
        object-position: center;
        overflow: hidden;
        background-color: var(--mosi-black);
    }
</style>
