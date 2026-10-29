<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import { update_user_info } from "$lib/services/user.service.js";
    import { user } from "$lib/stores/user.js";
    import { onMount } from "svelte";

    let new_firstname = $state("");
    let new_lastname = $state("");
    let form_state = $state("start");

    onMount(() => {
        new_firstname = $user.firstname;
        new_lastname = $user.lastname;
    });

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        update_user_info({ firstname: new_firstname, lastname: new_lastname })
            .then(() => (form_state = "success"))
            .catch(() => {
                new_firstname = $user.firstname;
                new_lastname = $user.lastname;
                form_state = "invalid";
            });
    }
</script>

{#if $user}
    <div class="user-profile-form">
        <h2>Modifier votre profile</h2>
        <form id="update-profile" class="mt-4" onsubmit={on_submit}>
            <TextField
                value={$user.username}
                name="username"
                label="Nom d'utilisateur"
                disabled={true}
            />
            <TextField
                value={$user.email}
                name="email"
                label="Email"
                disabled={true}
            />

            <TextField
                bind:value={new_lastname}
                name="lastname"
                label="Nom"
                required={false}
                error_message="Ce nom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
                invalid={form_state === "invalid"}
            />
            <TextField
                bind:value={new_firstname}
                name="firstname"
                label="Prénom"
                required={false}
                error_message="Ce prénom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
                invalid={form_state === "invalid"}
            />

            <div class="mb-3">
                <button class="btn btn-outline-primary me-2" type="submit">
                    Modifier mes informations
                </button>
                {#if form_state === "success"}
                    <h6 class="text-success my-1">
                        Vos informations ont bien été mises à jour !
                    </h6>
                {:else if form_state === "invalid"}
                    <h6 class="text-danger my-1">
                        Veuillez entrer des données valides !
                    </h6>
                {/if}
            </div>
        </form>
    </div>
{/if}
