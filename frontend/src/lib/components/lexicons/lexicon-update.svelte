<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import InviteCodeField from "$lib/components/fields/invite-code-field.svelte";
    import LexiconVisibilityField from "$lib/components/fields/lexicon-visibility-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { update_lexicon_info } from "$lib/services/lexicons.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import LexiconDelete from "./lexicon-delete.svelte";

    /**
     * @typedef {import('$lib/entities/lexicon.js').Lexicon} Lexicon
     */

    /** @type {Lexicon} */
    let { id, name, description, source_url, is_public, invitation_code } =
        $props();

    /** Update of the lexicon: its errors are shown in the form. */
    const updating = new AsyncTask(update_lexicon_info, { report: false });
    /** @type {boolean} True once the lexicon has been updated. */
    let done = $state(false);
    /** True when the name was refused by the API (other errors are shown below the form). */
    let invalid_name = $derived(updating.error?.status === 422);

    /**
     * Saves the information of the lexicon.
     *
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        done = await updating.run(id, name, description, source_url ?? "");
    }
</script>

<div class="create-lexicon mx-auto" style="max-width: 60rem">
    <h1>Paramètres du lexique</h1>
    <p>
        Ici vous pourrez modifier les informations de votre lexique et consulter
        ou changer le code d'invitation.
    </p>

    <form id="update-profile" class="mt-4" onsubmit={on_submit}>
        <TextField
            bind:value={name}
            name="name"
            label="Nom du lexique"
            placeholder="Un nom facile à retenir !"
            invalid={invalid_name}
            error_message="Le nom du lexique doit faire entre 3 et 50 caractères."
        />
        <TextField
            bind:value={description}
            name="description"
            label="Description du lexique"
            type="text-area"
            placeholder="Vous n'avez pas encore de description..."
            required={false}
        />

        <TextField
            bind:value={source_url}
            name="url"
            label="Site web associé (facultatif)"
            placeholder="www.example.com"
            required={false}
        />

        <div class="mb-3">
            <LoadingButton
                class="btn btn-outline-success me-2"
                type="submit"
                loading={updating.pending}
            >
                Sauvegarder les modifications
            </LoadingButton>
            {#if done}
                <h6 class="alert alert-success mt-3">
                    Le lexique a été modifié avec succès !
                </h6>
            {:else if updating.error && !invalid_name}
                <h6 class="alert alert-danger mt-3">
                    {updating.error.message}
                </h6>
            {/if}
        </div>
    </form>

    <div class="mt-4">
        <h2>Code d'invitation</h2>
        <InviteCodeField {invitation_code} lexicon_id={id}></InviteCodeField>
    </div>

    <LexiconDelete lexicon_id={id}></LexiconDelete>
    {#if is_public}
        <LexiconVisibilityField lexicon_id={id}></LexiconVisibilityField>
    {/if}
</div>
