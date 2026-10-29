<script>
    import AddIcon from '../icons/add-icon.svelte'

    let {onclick} = $props()
</script>


<button class="mosi-button" onclick={onclick}>
    <AddIcon/>
</button>


<style>
    .mosi-button {
        all: unset; /* reset browser styles */
        display: block;
        width: 2em;
        height: 2em;
        cursor: pointer;
        color: var(--mosi-blue-1);
    }

    .mosi-button:hover, .mosi-button:active {
        color: var(--mosi-blue-2);
    }

    .mosi-button:focus-visible {
        outline: 2px solid red;
    }
</style>
