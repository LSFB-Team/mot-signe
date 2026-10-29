<script>
    import { send_reset_password_email } from "$lib/services/login.service.js";

    /** @type {String} **/
    let email = $state("");

    /**@type {String}**/
    let form_state = $state("start");

    function reset_password() {
        send_reset_password_email(email)
            .then((response) => {
                form_state = "success";
            })
            .catch((error) => {
                form_state = "error";
            });
    }
</script>

<div class="user-profile mx-auto" style="max-width: 30rem">
    <h2>Réinitialiser le mot de passe</h2>
    <div class="input-group mt-5">
        <input
            type="email"
            class="form-control"
            required
            bind:value={email}
            placeholder="votre email..."
        />
        <button
            class="btn btn-outline-primary"
            type="button"
            onclick={reset_password}>Envoyer</button
        >

        {#if form_state === "success"}
            <div class="alert alert-success mt-3">
                Un email de réinitialisation a été envoyé à {email}. N'oubliez
                pas de vérifier votre dossier spam !
            </div>
        {:else if form_state === "error"}
            <div class="alert alert-danger mt-3">
                Votre compte n'existe pas ou l'email est invalide.
            </div>
        {/if}
    </div>
</div>
