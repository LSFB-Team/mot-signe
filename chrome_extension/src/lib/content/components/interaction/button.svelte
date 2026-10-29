<script>
    let {onclick = () => {}, children} = $props()
</script>


<button class="mosi-button" onclick={() => { onclick() }}>
    {@render children()}
</button>


<style>
    .mosi-button {
        all: unset; /* reset browser styles */
        overflow: hidden;
        display: inline-block;
        --mosi-color: var(--mosi-blue-1);
        color: var(--mosi-black);
        background-color: var(--mosi-white);

        padding: .5em 1em;
        font-size: 1em;
        border: .1em solid var(--mosi-color);
        border-radius: .2em;

        position: relative;
        isolation: isolate;
    }

    .mosi-button::after {
        content: '';
        position: absolute;
        z-index: -1;
        inset: 0;

        background: var(--mosi-color);

        transform-origin: right;
        transform: scale(0, 1.1);
        transition: transform 250ms;
    }

    .mosi-button:hover::after, .mosi-button:focus::after {
        transform-origin: left;
        transform: scale(1, 1.1);
    }

    .mosi-button:focus-visible {
        outline: 2px solid red;
    }
</style>
