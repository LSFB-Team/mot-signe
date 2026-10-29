<script>
    import WordTag from './word-tag.svelte'
    import AddCircle from '../interaction/add-circle.svelte'

    let {words = $bindable(), editable = false} = $props()

    function handle_add_word() {
        // todo: focus new word
        words = [...words, ""]
    }

    function handle_update_word(index, new_value) {
        const updated_word = [...words]
        updated_word[index] = new_value
        words = [...updated_word]
    }
</script>

<ul class="mosi-word-tags">
    {#each words as word, index}
        <WordTag value={word} {editable} on_updated={(new_value) => handle_update_word(index, new_value)}/>
    {/each}
    {#if editable}
        <AddCircle onclick={handle_add_word}/>
    {/if}
</ul>


<style>
    .mosi-word-tags {
        padding: .8em 0;
        list-style: none;
        display: flex;
        flex-wrap: wrap;
        gap: .4em;
    }
</style>
