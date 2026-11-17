<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { join_lexicon } from "$lib/services/lexicons.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /** @type {string} */
    let invitation_code = $state("");

    /** Membership request: its errors are shown under the field. */
    const joining = new AsyncTask(join_lexicon, { report: false });
    /** @type {boolean} True once the request has been sent. */
    let done = $state(false);

    /**
     * Sends the membership request.
     *
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        done = await joining.run(invitation_code);
        if (done) {
            invitation_code = "";
        }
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
            invalid={!!joining.error}
            error_message={joining.error?.message}
            required={true}
        />

        <div class="mb-3">
            <LoadingButton
                class="btn btn-outline-primary me-2"
                type="submit"
                loading={joining.pending}
            >
                Rejoindre
            </LoadingButton>
            {#if done}
                <h6 class="alert alert-success mt-3">
                    Votre demande d'ajout a été envoyée. Le lexique apparaîtra
                    dans la liste dés que l'administrateur l'aura validée.
                </h6>
            {/if}
        </div>
    </form>
</div>
