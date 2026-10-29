<script>
    import WordTags from './word-tags.svelte'

    /**
     * @type {{words: import('../../entities/word.js').Word[], editable: boolean}}
     */
    let {words, editable} = $props()
    let word_values = $derived(words.map(word => word.word))
</script>


<WordTags words={word_values} {editable}/>
