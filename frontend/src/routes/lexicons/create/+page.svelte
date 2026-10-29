<script>
    import LexiconCreate from "$lib/components/lexicons/lexicon-create.svelte";
    import NeedAuthentication from "$lib/components/need-authentication.svelte";
</script>

<section class="mt-2">
    <NeedAuthentication>
        <LexiconCreate />
    </NeedAuthentication>
</section>
