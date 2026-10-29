<script>
    import Cross from '../icons/cross.svelte'
    import {close_application} from '../../services/modal.js'
</script>


<button class="mosi-close-button" onclick={() => {close_application()}}>
    <Cross/>
</button>


<style>
    .mosi-close-button {
        all: unset;
        position: absolute;
        top: -1.5em;
        right: -1.5em;
        width: 3em;
        height: 3em;
        border-radius: 50%;
        box-shadow: var(--mosi-gray-3) .3em .3em 1.6em;
        background-color: var(--mosi-blue-1);
        z-index: 10;
        color: var(--mosi-white);
    }

    .mosi-close-button:focus-visible {
        outline: 2px solid red;
    }
</style>
