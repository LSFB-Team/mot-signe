<script>
    import LexiconUpdate from "$lib/components/lexicons/lexicon-update.svelte";
    let { data } = $props();

    /**
     * @typedef {import('$lib/entities/lexicon.js').Lexicon} Lexicon
     */

    let lexicon_membership = $derived(data.lexicon_membership);

    /** @type {Lexicon} */
    let lexicon = $derived(data.lexicon_membership.lexicon);

    $inspect(lexicon);
</script>

<section class="mt-2">
    {#if lexicon_membership && lexicon_membership.is_admin}
        <LexiconUpdate {...lexicon}></LexiconUpdate>
    {/if}
</section>
