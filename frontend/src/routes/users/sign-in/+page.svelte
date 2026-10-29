<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import { sign_in } from "$lib/services/login.service.js";
    import { goto } from "$app/navigation";

    /** @type {string} */
    let username_or_email = $state("");
    /** @type {string} */
    let password = $state("");
    /** @type {boolean} */
    let invalid = $state(false);

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        try {
            await sign_in({ username_or_email, password });
            await goto("/dashboard");
        } catch (/** @type {any} */ error) {
            invalid = true;
            event.stopPropagation();
        }
    }
</script>

<section class="mx-auto">
    <h2>Veuillez vous connecter !</h2>

    <form id="sign-in-form" class="mt-4 needs-validation" onsubmit={on_submit}>
        <TextField
            name="username"
            autocomplete="username"
            bind:value={username_or_email}
            label="Nom d'utilisateur ou adresse email"
            error_message="Nom d'utilisateur ou mot de passe invalide"
            {invalid}
        />
        <TextField
            name="password"
            bind:value={password}
            label="Mot de passe"
            type="password"
            {invalid}
        />

        <div class="mb-3">
            <button class="btn btn-outline-primary me-2" type="submit">
                Connexion
            </button>
            <a href="/users/sign-up" class="btn btn-outline-secondary me-2">
                Créer un compte
            </a>

            <a href="/users/password_reset" class="btn btn-light me-2"
                >Mot de passe oublié
            </a>
        </div>
        {#if invalid === true}
            <h6 class="text-danger my-1">
                Si vous venez de créér votre compte, veuillez valider votre
                adresse email avant de vous connecter.
                <br />
                <a href="/users/validate/send"> Valider mon adresse email </a>
            </h6>
        {/if}
    </form>
</section>
