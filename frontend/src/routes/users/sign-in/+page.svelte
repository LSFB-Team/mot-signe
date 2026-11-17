<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { sign_in } from "$lib/services/login.service.js";
    import { goto } from "$app/navigation";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /** @type {string} */
    let username_or_email = $state("");
    /** @type {string} */
    let password = $state("");

    /** Sign in request: its errors are shown in the form. */
    const signing_in = new AsyncTask(sign_in, { report: false });

    /** True when the credentials were refused (other errors, e.g. network, are shown separately). */
    let invalid = $derived(signing_in.error?.status === 401);

    /**
     * Signs the user in, then goes to the dashboard.
     *
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        if (await signing_in.run({ username_or_email, password })) {
            await goto("/dashboard");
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
            <LoadingButton
                class="btn btn-outline-primary me-2"
                type="submit"
                loading={signing_in.pending}
            >
                Connexion
            </LoadingButton>
            <a href="/users/sign-up" class="btn btn-outline-secondary me-2">
                Créer un compte
            </a>

            <a href="/users/password_reset" class="btn btn-light me-2"
                >Mot de passe oublié
            </a>
        </div>
        {#if signing_in.error && !invalid}
            <div class="alert alert-danger" role="alert">
                {signing_in.error.message}
            </div>
        {/if}
        {#if invalid}
            <h6 class="text-danger my-1">
                Si vous venez de créér votre compte, veuillez valider votre
                adresse email avant de vous connecter.
                <br />
                <a href="/users/validate/send"> Valider mon adresse email </a>
            </h6>
        {/if}
    </form>
</section>
