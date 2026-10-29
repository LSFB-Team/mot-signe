<script>
    import WordTags from './word-tags.svelte'

    /**
     * @type {{words: string[]}}
     */
    let {words = $bindable()} = $props()
</script>


<WordTags bind:words={words} editable={true} />