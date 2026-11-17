<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { create_new_lexicon } from "$lib/services/lexicons.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import { goto } from "$app/navigation";

    let name = $state("");
    let description = $state("");
    let url = $state("");

    /** Creation of the lexicon: its errors are shown in the form. */
    const creating = new AsyncTask(create_new_lexicon, { report: false });
    /** True when the name was refused by the API (other errors, e.g. network, are shown below). */
    let invalid_name = $derived(creating.error?.status === 422);

    /**
     * Creates the lexicon, then goes to the lexicons of the user.
     *
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        if (await creating.run(name, description, url)) {
            await goto("/lexicons/me");
        }
    }
</script>

<div class="create-lexicon mx-auto" style="max-width: 40rem">
    <h1>Créer un nouveau lexique</h1>
    <p>
        Vous pourrez y organiser vos signes et les partager avec d'autres
        utilisateurs.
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
            placeholder="Une courte description de votre lexique ..."
            required={false}
        />

        <TextField
            bind:value={url}
            name="url"
            label="Site web associé (facultatif)"
            placeholder="www.example.com"
            required={false}
        />

        <div class="mb-3">
            <LoadingButton
                class="btn btn-outline-primary me-2"
                type="submit"
                loading={creating.pending}
            >
                Créer un lexique
            </LoadingButton>
            {#if creating.error && !invalid_name}
                <h6 class="alert alert-danger mt-3">
                    {creating.error.message}
                </h6>
            {/if}
        </div>
    </form>
</div>
