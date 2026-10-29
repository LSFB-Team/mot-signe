<script>
    import EditableText from "../interaction/editable-text.svelte";

    let {value=$bindable(), editable=false, on_updated=() => {}} = $props()
</script>


<li class="mosi-word">
    {#if editable}
        <EditableText bind:value={value} {on_updated} />
    {:else}
        {value}
    {/if}
</li>


<style>
    .mosi-word {
        display: inline-block;
        padding: .1em .5em;
        border-radius: .2em;
        box-shadow: rgba(100, 100, 100, 0.2) 0 .1rem .8rem 0;
        background-color: var(--mosi-blue-3);
        font-size: 1.2em;
    }
</style>