<script>
    import NeedAuthentication from "$lib/components/need-authentication.svelte";
    import LexiconJoin from "$lib/components/lexicons/lexicon-join.svelte";
</script>

<section class="mt-2">
    <NeedAuthentication>
        <LexiconJoin></LexiconJoin>
    </NeedAuthentication>
</section>
