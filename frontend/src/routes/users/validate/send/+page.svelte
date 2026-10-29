<script>
    import TextField from '$lib/components/fields/text-field.svelte'
    import {send_validation_email} from '$lib/services/login.service.js'

    /** @type {string} */
    let email = $state('')
    /** @type {string} */
    let form_state = $state('start')
    /** @type {string} */
    let error_message = $state('')

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault()

        send_validation_email(email)
            .then(() => (form_state = 'success'))
            .catch((error) => {
                form_state = 'invalid'
                error_message = error.message
                event.stopPropagation()
            })
    }
</script>

<section class="mt-2">
    <div class="mx-auto" style="max-width: 50rem">
        <h2>Renvoyer un lien de validation de compte</h2>

        <form
                id="sign-in-form"
                class="mt-4 needs-validation"
                onsubmit={on_submit}
        >
            <TextField
                    name="email"
                    bind:value={email}
                    label="Adresse email"
                    type="email"
                    placeholder="mail@example.com"
            />

            <div class="mb-3">
                <button class="btn btn-outline-primary me-2" type="submit">
                    Renvoyer le lien de validation
                </button>
                <a href="/users/sign-in" class="btn btn-outline-secondary me-2">
                    Se connecter
                </a>
            </div>

            {#if form_state === "invalid"}
                <h6 class="text-danger my-1">
                    {error_message}
                </h6>
            {:else if form_state === "success"}
                <h6 class="text-success my-1">
                    Un email de validation a été envoyé à {email}
                </h6>
            {/if}
        </form>
    </div>
</section>
