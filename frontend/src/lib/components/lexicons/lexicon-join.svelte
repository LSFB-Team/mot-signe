<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import { join_lexicon } from "$lib/services/lexicons.service";

    /** @type {String} */
    let invitation_code = $state("");

    /** @type {String} */
    let form_state = $state("start");

    /** @type {String} */
    let error_message = $state("");

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        join_lexicon(invitation_code)
            .then((response) => {
                form_state = "success";
                invitation_code = "";
            })
            .catch((error) => {
                console.log(error.status);
                if (error.status === 400) {
                    error_message =
                        "Vous êtes déjà membre ou en attente de ce lexique.";
                } else if (error.status === 404) {
                    error_message = "Le code d'invitation est invalide.";
                } else {
                    error_message =
                        "Une erreur est survenue. Réessayez plus tard.";
                }
                form_state = "invalid";
            });
    }
</script>

<div class="create-lexicon mx-auto" style="max-width: 40rem">
    <h1>Rejoindre un lexique</h1>
    <p>
        Pour rejoindre un lexique, demandez un code d'accès à l'administrateur
        de celui-ci.
    </p>

    <form id="update-profile" class="mt-4" onsubmit={on_submit}>
        <TextField
            bind:value={invitation_code}
            name="invitation_token"
            label="Code d'invitation"
            placeholder="Code..."
            invalid={form_state === "invalid"}
            {error_message}
            required={true}
        />

        <div class="mb-3">
            <button class="btn btn-outline-primary me-2" type="submit">
                Rejoindre
            </button>
            {#if form_state === "success"}
                <h6 class="alert alert-success mt-3">
                    Votre demande d'ajout a été envoyée. Le lexique apparaîtra
                    dans la liste dés que l'administrateur l'aura validée.
                </h6>
            {/if}
        </div>
    </form>
</div>
