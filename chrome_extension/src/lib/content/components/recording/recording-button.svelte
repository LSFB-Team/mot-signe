<script>
    /** @type {string} */
    export let phase = 'start'
    /** @type {function} */
    export let onclick = () => {}
</script>


<button id="mosi-recording-button"
        onclick={onclick}
        disabled={phase !== 'start'}
        class:mosi-recording={phase === 'recording'}>
    {#if phase === 'start'}
        Enregistrer
    {:else if phase === 'waiting'}
        Paré...
    {:else if phase === 'recording'}
        Signez !
    {/if}
</button>


<style>
    #mosi-recording-button {
        display: block;
        width: 8em;
        height: 3em;
        margin: 2em auto;
        border-radius: .2em;
        background-color: white;
        font-size: 1.8em;
        font-weight: bold;
        text-align: center;
        box-shadow: 0 .1em .5em .1em rgba(0, 0, 0, .1);
        transition: transform 150ms, box-shadow 150ms;
    }

    #mosi-recording-button:hover {
        /*transform: scale(1.01);*/
        /*box-shadow: 0 .3em 1em -.15em rgba(0, 0, 0, 0.75);*/
        box-shadow: 0 .1em .5em .4em rgba(0, 0, 0, .1);
    }

    #mosi-recording-button:active, #mosi-recording-button:focus, #mosi-recording-button:disabled {
        transform: scale(.99);
        box-shadow: 0 .1em .5em .4em rgba(0, 0, 0, .1);
    }

    #mosi-recording-button.mosi-recording {
        color: crimson;
    }

    #mosi-recording-button:focus-visible {
        outline: 2px solid red;
    }
</style>