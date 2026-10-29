<script>
    import SignSearch from "$lib/components/signs/interaction/sign-search.svelte";
</script>

<main class="container">
    <h1 class="mt-4">Gérer mes signes</h1>

    <SignSearch my_signs={true}></SignSearch>

    <a class="btn btn-primary btn-lg" href="/signs/new" role="button"
        >Enregistrer un nouveau signe</a
    >
</main>
