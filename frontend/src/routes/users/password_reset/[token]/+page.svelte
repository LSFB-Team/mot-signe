<script>
    import { page } from "$app/state";
    import TextField from "$lib/components/fields/text-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { reset_user_password } from "$lib/services/login.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /** @type {String} **/
    let password = $state("");

    /** @type {String} **/
    let passwordConfirmation = $state("");

    /** Reset of the password: its errors are shown below the form. */
    const resetting = new AsyncTask(reset_user_password, { report: false });
    /** @type {boolean} True once the password has been reset. */
    let done = $state(false);

    /** @type {boolean} **/
    let password_not_matching = $derived(password !== passwordConfirmation);

    /** @type {boolean} **/
    let password_too_short = $derived(password.length < 3);

    /**
     * Resets the password with the token of the URL.
     */
    async function handle_password_reset() {
        if (password_too_short || password_not_matching) {
            return;
        }
        done = await resetting.run(/** @type {string} */ (page.params.token), password);
    }
</script>

<section class="mt-2">
    <div class="user-profile mx-auto" style="max-width: 30rem">
        <h2>Réinitialiser votre mot de passe</h2>

        <div class="mb-2">
            <TextField
                bind:value={password}
                name="password"
                type="password"
                label="Nouveau mot de passe"
                error_message="Le mot de passe doit contenir au moins 3 caractères."
                invalid={password_too_short}
            />
            <TextField
                bind:value={passwordConfirmation}
                name="password_confirm"
                type="password"
                label="Confirmation du nouveau mot de passe"
                error_message="Les mots de passe ne correspondent pas."
                invalid={password_not_matching}
            />

            <div class="mb-3">
                <LoadingButton
                    type="button"
                    class="btn btn-outline-primary me-2"
                    loading={resetting.pending}
                    onclick={handle_password_reset}
                >
                    Réinitialiser mon mot de passe
                </LoadingButton>

                {#if done}
                    <h6 id="password-success" class="alert alert-success mt-4">
                        Votre mot de passe a été mis à jour. Vous pouvez vous
                        connecter
                    </h6>
                {:else if resetting.error}
                    <h6 id="password-error" class="alert alert-danger mt-4">
                        {resetting.error.message}
                    </h6>
                {/if}
            </div>
        </div>
    </div>
</section>
