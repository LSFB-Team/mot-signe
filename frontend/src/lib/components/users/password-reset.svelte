<script>
    import TextField from '$lib/components/fields/text-field.svelte'
    import LoadingButton from '$lib/components/feedback/loading-button.svelte'
    import {update_user_password} from '$lib/services/user.service.js'
    import {AsyncTask} from '$lib/utils/async-task.svelte.js'

    /** @type {HTMLFormElement} */
    let form

    let old_password = $state('')
    let new_password = $state('')
    let new_password_confirm = $state('')

    let password_not_matching = $derived(new_password !== new_password_confirm)

    /** Update of the password: its errors are shown in the form. */
    const updating = new AsyncTask(update_user_password, { report: false })
    /** @type {boolean} True once the password has been updated. */
    let done = $state(false)

    let ill_formatted_password = $derived(updating.error?.status === 422)
    let wrong_password = $derived(updating.error?.status === 400)
    /** Errors that don't concern a field (network, server...). */
    let other_error = $derived(updating.error && !ill_formatted_password && !wrong_password ? updating.error : null)

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault()
        if (password_not_matching) {
            return
        }
        done = await updating.run({old_password, new_password})
        form.reset()
    }
</script>

<h2 class="mt-2">Changer de mot de passe</h2>
<form
        id="update-password"
        class="mt-2"
        bind:this={form}
        onsubmit={on_submit}
>
    <TextField
            bind:value={old_password}
            name="old_password"
            type="password"
            label="Ancien mot de passe"
            error_message="Le mot de passe est incorrect."
            invalid={wrong_password}
    />
    <TextField
            bind:value={new_password}
            name="password"
            type="password"
            label="Nouveau mot de passe"
            error_message="Le mot de passe doit contenir au moins 3 caractères."
            invalid={ill_formatted_password}
    />
    <TextField
            bind:value={new_password_confirm}
            name="password_confirm"
            type="password"
            label="Confirmation du nouveau mot de passe"
            error_message="Les mots de passe ne correspondent pas."
            invalid={password_not_matching}
    />

    <div class="mb-3">
        {#if done}
            <h6 id="password-success" class="alert alert-success">
                Votre mot de passe a été mis à jour.
            </h6>
        {:else if other_error}
            <h6 class="alert alert-danger">{other_error.message}</h6>
        {/if}
        <LoadingButton class="btn btn-outline-primary me-2" type="submit" loading={updating.pending}>
            Modifier mon mot de passe
        </LoadingButton>
    </div>
</form>
