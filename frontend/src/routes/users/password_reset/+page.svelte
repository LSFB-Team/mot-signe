<script>
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { send_reset_password_email } from "$lib/services/login.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /** @type {string} **/
    let email = $state("");
    /** Email the reset link was sent to (the field may be edited afterwards). */
    let sent_to = $state("");

    /** Sending of the email: its errors are shown below the field. */
    const sending = new AsyncTask(send_reset_password_email, { report: false });

    /**
     * Sends the reset email.
     *
     * @param {SubmitEvent} event
     */
    async function reset_password(event) {
        event.preventDefault();
        if (await sending.run(email)) {
            sent_to = email;
        }
    }
</script>

<div class="user-profile mx-auto" style="max-width: 30rem">
    <h2>Réinitialiser le mot de passe</h2>
    <form class="input-group mt-5" onsubmit={reset_password}>
        <input
            type="email"
            class="form-control"
            required
            bind:value={email}
            placeholder="votre email..."
        />
        <LoadingButton
            class="btn btn-outline-primary"
            type="submit"
            loading={sending.pending}>Envoyer</LoadingButton
        >
    </form>

    {#if sending.error}
        <div class="alert alert-danger mt-3">
            {sending.error.message}
        </div>
    {:else if sent_to && !sending.pending}
        <div class="alert alert-success mt-3">
            Un email de réinitialisation a été envoyé à {sent_to}. N'oubliez pas
            de vérifier votre dossier spam !
        </div>
    {/if}
</div>
