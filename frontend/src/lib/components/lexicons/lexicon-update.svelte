<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import InviteCodeField from "$lib/components/fields/invite-code-field.svelte";
    import LexiconVisibilityField from "$lib/components/fields/lexicon-visibility-field.svelte";
    import { update_lexicon_info } from "$lib/services/lexicons.service";
    import LexiconDelete from "./lexicon-delete.svelte";

    /**
     * @typedef {import('$lib/entities/lexicon.js').Lexicon} Lexicon
     */

    /** @type {Lexicon} */
    let { id, name, description, source_url, is_public, invitation_code } =
        $props();

    /** @type {String} */
    let form_state = $state("in_progress");

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        update_lexicon_info(id, name, description, source_url)
            .then(() => {
                form_state = "success";
            })
            .catch((error) => {
                console.error(error);
                form_state = "error";
            });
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
            invalid={form_state === "invalid"}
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
            <button class="btn btn-outline-success me-2" type="submit">
                Sauvegarder les modifications
            </button>
            {#if form_state === "success"}
                <h6 class="alert alert-success mt-3">
                    Le lexique a été modifié avec succès !
                </h6>
            {:else if form_state === "error"}
                <h6 class="alert alert-danger mt-3">
                    Une erreur est survenue. Réessayez plus tard.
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
