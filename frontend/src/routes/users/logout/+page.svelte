<script>
    import { onMount } from "svelte";
    import { sign_out } from "$lib/services/login.service.js";

    onMount(() => {
        sign_out();
    });
</script>

<section class="mx-auto mt-5">
    <div class="alert alert-primary text-center" role="alert">
        Vous êtes maintenant déconnecté
    </div>
</section>

<style>
    section {
        max-width: 30rem;
        margin-top: 10 rem auto;
    }
</style>
