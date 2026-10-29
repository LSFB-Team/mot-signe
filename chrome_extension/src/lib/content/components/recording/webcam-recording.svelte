<script>
    import Webcam from '../interaction/webcam.svelte'
    import ProgressBar from './progress-bar.svelte'

    /*let {stream = $bindable()} = $props()*/

    /** @type {string} */
    export let phase = 'start'
    /** @type {MediaStream | null} */
    export let stream = null
</script>


<div id="mosi-webcam-recording">
    <div class="mosi-video-container">
        <Webcam bind:stream={stream}/>
    </div>
    {#if phase === 'start'}
        <div class="mosi-overlay">
            <p>Appuyez sur le bouton enregistrer lorsque vous êtes prêts !</p>
        </div>
    {:else if phase === 'waiting'}
        <div class="mosi-overlay">
            <p>Tenez-vous prêt !</p>
        </div>
    {:else if phase === 'recording'}
        <ProgressBar/>
    {/if}
</div>


<style>
    #mosi-webcam-recording {
        display: block;
        position: relative;
        width: 100%;
        aspect-ratio: 16 / 9;
        overflow: hidden;
        border-radius: .5em;
        background-color: var(--mosi-black);
        flex: 0 0 auto;
        min-height: 0;
    }

    .mosi-video-container {
        display: block;
        position: relative;
        width: 100%;
        height: 100%;
    }

    .mosi-overlay {
        position: absolute;
        inset: 0;
        display: grid;
        place-items: center;
        background-color: rgba(0, 0, 0, 0.5);
        color: white;
    }

    .mosi-overlay > p {
        display: block;
        max-width: 50%;
        font-size: 1.2em;
        text-align: center;
    }
</style>
