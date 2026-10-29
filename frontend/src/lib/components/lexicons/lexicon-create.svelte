<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import { create_new_lexicon } from "$lib/services/lexicons.service";
    import { goto } from "$app/navigation";

    let form_state = $state("start");
    let name = $state("");
    let description = $state("");
    let url = $state("");

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        create_new_lexicon(name, description, url)
            .then((response) => {
                goto("/lexicons/me");
            })
            .catch((error) => {
                form_state = "invalid";
            });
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
            invalid={form_state === "invalid"}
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
            <button class="btn btn-outline-primary me-2" type="submit">
                Créer un lexique
            </button>
            {#if form_state === "success"}
                <h6 class="alert alert-success mt-3">
                    Le lexique a été créé avec succès !
                </h6>
            {/if}
        </div>
    </form>
</div>
