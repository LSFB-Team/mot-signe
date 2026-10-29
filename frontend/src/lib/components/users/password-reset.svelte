<script>
    import TextField from '$lib/components/fields/text-field.svelte'
    import {update_user_password} from '$lib/services/user.service.js'
    import {INVALID_DATA, USER_WRONG_CREDENTIALS} from '$lib/errors/error-codes.js'

    /** @type {HTMLFormElement} */
    let form

    let old_password = $state('')
    let new_password = $state('')
    let new_password_confirm = $state('')

    let form_state = $state('start')
    let password_not_matching = $derived(new_password !== new_password_confirm)
    let ill_formatted_password = $state(false)
    let wrong_password = $state(false)

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault()
        if (password_not_matching) {
            event.stopPropagation()
            return
        }
        ill_formatted_password = false
        wrong_password = false
        update_user_password({old_password, new_password})
            .then(() => {
                form_state = 'success'
            })
            .catch(({code}) => {
                form_state = 'invalid'
                if (code === INVALID_DATA) {
                    ill_formatted_password = true
                } else if (code === USER_WRONG_CREDENTIALS) {
                    wrong_password = true
                }
            })
            .finally(() => (form.reset()))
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
        {#if form_state === 'success'}
            <h6 id="password-success" class="alert alert-success">
                Votre mot de passe a été mis à jour.
            </h6>
        {/if}
        <button class="btn btn-outline-primary me-2" type="submit">
            Modifier mon mot de passe
        </button>
    </div>
</form>
