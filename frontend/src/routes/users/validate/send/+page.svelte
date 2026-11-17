<script>
    import TextField from '$lib/components/fields/text-field.svelte'
    import LoadingButton from '$lib/components/feedback/loading-button.svelte'
    import {send_validation_email} from '$lib/services/login.service.js'
    import {AsyncTask} from '$lib/utils/async-task.svelte.js'

    /** @type {string} */
    let email = $state('')
    /** Email the link was sent to (the field may be edited afterwards). */
    let sent_to = $state('')

    /** Sending of the email: its errors are shown in the form. */
    const sending = new AsyncTask(send_validation_email, { report: false })

    /**
     * @param {SubmitEvent} event
     */
    async function on_submit(event) {
        event.preventDefault()
        if (await sending.run(email)) {
            sent_to = email
        }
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
                <LoadingButton class="btn btn-outline-primary me-2" type="submit" loading={sending.pending}>
                    Renvoyer le lien de validation
                </LoadingButton>
                <a href="/users/sign-in" class="btn btn-outline-secondary me-2">
                    Se connecter
                </a>
            </div>

            {#if sending.error}
                <h6 class="text-danger my-1">
                    {sending.error.message}
                </h6>
            {:else if sent_to && !sending.pending}
                <h6 class="text-success my-1">
                    Un email de validation a été envoyé à {sent_to}
                </h6>
            {/if}
        </form>
    </div>
</section>
