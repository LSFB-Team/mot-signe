<script>
    import {fade} from 'svelte/transition'
    import Arrow from "../icons/arrow.svelte"

    let {onclick = () => {}, direction='right'} = $props()
</script>


<button transition:fade={{duration: 100}} class="mosi-nav-button" onclick="{onclick}" tabindex="0">
    <Arrow direction={direction} />
</button>


<style>
    .mosi-nav-button {
        all: unset;

        width: 2.4em;
        height: 2.4em;
        background-color: var(--mosi-blue-1);
        color: var(--mosi-white);

        border: .15em solid white;
        border-radius: .4rem;
    }

    .mosi-nav-button:focus-visible {
        outline: 2px solid red;
    }
</style>
