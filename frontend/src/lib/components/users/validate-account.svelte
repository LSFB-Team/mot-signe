<script>
    import { onMount } from "svelte";
    import { validate_email } from "$lib/services/login.service";

    /** @type {string} */
    let validation_status = $state("in_progress");

    /** @type {string} */
    let token = $props();

    onMount(() => {
        // TODO check why token is not a string
        validate_email(token.token)
            .then((response) => {
                validation_status = "success";
            })
            .catch(() => {
                validation_status = "error";
            });
    });
</script>

<div class="mx-auto" style="max-width: 50rem">
    {#if validation_status === "success"}
        <div class="alert alert-success" role="alert">
            Votre compte a bien été validé.
        </div>
    {:else if validation_status === "error"}
        <div class="alert alert-danger" role="alert">
            Une erreur est survenue lors de la validation de votre compte.
            <a href="/users/validate/send" class="alert-link"
                >Renvoyer un mail de validation</a
            >
        </div>
    {:else}
        <div class="alert alert-info" role="alert">
            <div class="spinner-grow text-primary" role="status"></div>
            Validation en cours...
        </div>
    {/if}
    <h1>{token.token.token}</h1>
</div>
