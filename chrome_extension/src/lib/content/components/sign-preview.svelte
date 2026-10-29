<script>
    import {onMount} from 'svelte'
    import BrokenImg from './icons/broken-img.svelte'
    import Loading from './icons/loading.svelte'

    /** @type {{entry: import('../entities/lexical_entry.js').LexicalEntry}} */
    let {entry} = $props()
    /** @type {HTMLVideoElement | null} */
    let media_elem = $state(null)
    let media_state = $state('loading')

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
    <div class="sign-preview_overlay">
        {#if media_state === 'error'}
            <div class="sign-preview_overlay_icon">
                <BrokenImg/>
            </div>
        {:else if media_state === 'loading'}
            <div class="sign-preview_overlay_icon">
                <Loading/>
            </div>
        {/if}
    </div>
    {#if entry.video_ext === 'gif'}
        <img src={entry.video_url} alt="Aperçu du signe {entry.gloss}" loading="lazy" bind:this={media_elem}>
    {:else}
        <video src={entry.video_url} autoplay muted loop playsinline preload="metadata" bind:this={media_elem}></video>
    {/if}
</div>


<style>
    .sign-preview {
        position: relative;
        overflow: hidden;
        display: block;
        margin: 0 auto;
        width: 100%;
        min-height: 0;
        flex: 0 0 auto;
        aspect-ratio: 16/9;
        border-radius: .5em;
        background-color: var(--gms-black);
    }

    .sign-preview video, .sign-preview img {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: contain;
        object-position: center;
        background-color: black;
    }

    .sign-preview_overlay {
        position: absolute;
        inset: 0;
        display: grid;
        place-items: center;
        color: white;
    }

    .sign-preview_overlay:empty {
        display: none;
    }

    .sign-preview_overlay_icon {
        max-width: 25%;
        color: var(--gms-gray-3);
    }
</style>
