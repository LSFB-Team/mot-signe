<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { update_user_info } from "$lib/services/user.service.js";
    import { user } from "$lib/stores/user.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import { onMount } from "svelte";

    let new_firstname = $state("");
    let new_lastname = $state("");

    /** Update of the profile: its errors are shown in the form. */
    const updating = new AsyncTask(update_user_info, { report: false });
    /** @type {boolean} True once the profile has been updated. */
    let done = $state(false);
    /** True when the names were refused by the API (other errors, e.g. network, are shown as is). */
    let invalid = $derived(updating.error?.status === 422);

    onMount(() => {
        reset_names();
    });

    /**
     * Puts back the names of the current user in the fields.
     */
    function reset_names() {
        new_firstname = $user?.firstname ?? "";
        new_lastname = $user?.lastname ?? "";
    }

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault();
        done = await updating.run({
            firstname: new_firstname,
            lastname: new_lastname,
        });
        if (!done) {
            reset_names();
        }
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
                {invalid}
            />
            <TextField
                bind:value={new_firstname}
                name="firstname"
                label="Prénom"
                required={false}
                error_message="Ce prénom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
                {invalid}
            />

            <div class="mb-3">
                <LoadingButton
                    class="btn btn-outline-primary me-2"
                    type="submit"
                    loading={updating.pending}
                >
                    Modifier mes informations
                </LoadingButton>
                {#if done}
                    <h6 class="text-success my-1">
                        Vos informations ont bien été mises à jour !
                    </h6>
                {:else if updating.error}
                    <h6 class="text-danger my-1">
                        {updating.error.message}
                    </h6>
                {/if}
            </div>
        </form>
    </div>
{/if}
