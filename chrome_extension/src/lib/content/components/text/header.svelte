<script>
    let {children} = $props()
</script>


<div class="mosi-header">
    {@render children()}
</div>


<style>
    .mosi-header {
        display: block;
        font-size: 1.2em;
        text-align: center;
        margin-bottom: 1em;
    }

    .mosi-header > :global(span) {
        font-size: 1.2em;
    }

    .mosi-header > :global(#mosi_word) {
        font-weight: bold;
    }
</style>
