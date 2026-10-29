<script>
    import SignSearch from "$lib/components/signs/interaction/sign-search.svelte";

    let { data } = $props();
    let lexicon_id = $derived(data.lexicon_id);
</script>

<SignSearch {lexicon_id} show_sign_status={data.lexicon_membership.is_admin} />

<div class="lexicon-signs_actions">
    <a href="/signs/new">
        <button class="btn btn-primary">Ajouter un nouveau signe</button>
    </a>
</div>
