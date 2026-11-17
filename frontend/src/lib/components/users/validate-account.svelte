<!--
@component
Validates an account with the token of the validation email, and shows the result.

```svelte
<ValidateAccount token={page.params.token} />
```
-->

<script>
    import { onMount } from "svelte";
    import { validate_email } from "$lib/services/login.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /**
     * @typedef {Object} Props
     * @property {string} token - Token of the validation email.
     */

    /** @type {Props} */
    let { token } = $props();

    /** Validation of the account: its errors are shown on the page. */
    const validation = new AsyncTask(validate_email, { report: false });
    /** @type {boolean} True once the account is validated. */
    let done = $state(false);

    onMount(async () => {
        done = await validation.run(token);
    });
</script>

<div class="mx-auto" style="max-width: 50rem">
    {#if done}
        <div class="alert alert-success" role="alert">
            Votre compte a bien été validé.
        </div>
    {:else if validation.error}
        <div class="alert alert-danger" role="alert">
            {validation.error.message}
            <a href="/users/validate/send" class="alert-link"
                >Renvoyer un mail de validation</a
            >
        </div>
    {:else}
        <div class="alert alert-info" role="status">
            <span class="spinner-border spinner-border-sm" aria-hidden="true"></span>
            Validation en cours...
        </div>
    {/if}
</div>
