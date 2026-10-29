<script>
    import {onMount} from 'svelte'
    import MainPanel from './panels/main-panel.svelte'
    import CloseButton from './interaction/close-button.svelte'
    import {try_auto_login} from '../services/user.js'

    /** @type {HTMLDivElement | null} */
    let container = $state(null)

    function update_font_size() {
        if (!container) {
            return
        }
        const {width} = container.getBoundingClientRect()
        const font_size_base = width * 0.03
        container.style.setProperty('--mosi-font-size', `${font_size_base}px`)
    }

    onMount(() => {
        update_font_size()
        const resize_observer = new ResizeObserver(update_font_size)
        resize_observer.observe(container)
        try_auto_login().then()
        return () => {
            resize_observer.disconnect()
        }
    })
</script>

<div bind:this={container}>
    <MainPanel/>
    <CloseButton/>
</div>

<style>
    @import url('https://fonts.googleapis.com/css2?family=Open+Sans&display=swap');

    div {
        /* Reference metric is font-size in this project. */
        /* This value is dynamically updated based on the width of the modal. */
        --mosi-font-size: 10px;

        /* Those colors are shared in the components */
        --mosi-black: hsl(0, 0%, 0%);
        --mosi-white: hsl(0, 0%, 100%);
        --mosi-gray-1: hsl(0, 0%, 95%);
        --mosi-gray-2: hsl(0, 0%, 80%);
        --mosi-gray-3: hsl(0, 0%, 50%);
        --mosi-blue-1: hsl(179, 99%, 35%);
        --mosi-blue-2: hsl(179, 37.49%, 86.52%);
        --mosi-blue-3: hsl(180, 48%, 75%);

        position: relative;
        aspect-ratio: 12/16;
        max-width: 800px;
        width: min(calc(12 / 16 * 75vh), 95%);

        font-size: var(--mosi-font-size);
        font-family: 'Open Sans', sans-serif;
        color: var(--mosi-black);

        border-radius: 2%;
        box-shadow: 5px 5px 20px;
        background-color: var(--mosi-white);
    }

    div :global(:not(:is(svg, svg *))) {
        all: unset;
        font-size: var(--mosi-font-size);
    }

    /* Mobile portrait */
    @media (max-width: 767px) {
        div {
            width: min(calc(12 / 16 * 75vh), 95%);
        }
    }

    /* Mobile landscape and desktop */
    @media (max-width: 767px) {
        div {
            width: min(calc(12 / 16 * 90vh), 95%);
        }
    }
</style>
