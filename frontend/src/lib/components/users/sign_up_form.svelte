<!--
@component
Sign up form. The fields refused by the API are highlighted; other errors (network...) are shown below the form.

```svelte
<SignUpForm bind:user_created />
```
-->

<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { create_new_user } from "$lib/services/user.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /**
     * @typedef {Object} Props
     * @property {boolean} [user_created=false] - Bindable. Set to true once the account is created.
     */

    /** @type {Props} */
    let { user_created = $bindable(false) } = $props();

    /** @type {HTMLFormElement} */
    let form;

    /** Creation of the account: its errors are shown in the form. */
    const creating = new AsyncTask(create_new_user, { report: false });

    /**
     * Names of the fields refused by the API.
     * @type {string[]}
     */
    let invalid_fields = $derived.by(() => {
        const error = creating.error;
        if (error?.status === 422 && Array.isArray(error.details)) {
            return error.details.map((detail) => detail.loc?.[1]);
        }
        if (error?.status === 406) return ["email"];
        if (error?.status === 400) return ["username"];
        return [];
    });
    /** Error that doesn't concern a field (network, server...). */
    let other_error = $derived(
        creating.error && invalid_fields.length === 0 ? creating.error : null,
    );

    /** @type {boolean} */
    let passwords_not_matching = $state(false);

    /**
     * Creates the account with the values of the form.
     */
    async function submit_signup_form() {
        const form_data = new FormData(form);
        /** @param {string} name */
        const field = (name) => form_data.get(name)?.toString() ?? "";

        passwords_not_matching = field("password") !== field("password_confirm");
        if (passwords_not_matching) return;

        const created = await creating.run(
            field("username"),
            field("email"),
            field("firstname"),
            field("lastname"),
            field("password"),
        );
        if (created) {
            user_created = true;
            form.reset();
        }
    }
</script>

<section class="mx-auto">
    <h2>Créez votre compte...</h2>

    <form
        id="sign-up-form"
        class="mt-6"
        onsubmit={(event) => {
            event.preventDefault();
            submit_signup_form();
        }}
        bind:this={form}
    >
        <TextField
            name="username"
            label="Nom d'utilisateur"
            error_message="Ce nom d'utilisateur est invalide ou déjà utilisé. Vérifiez que celui-ci contient bien entre 3 et 50 caractères"
            invalid={invalid_fields.includes("username")}
        />

        <TextField
            name="email"
            label="Adresse email"
            error_message="L'adresse email est invalide. Peut-être est-elle déjà utilisée par un autre compte."
            type="email"
            invalid={invalid_fields.includes("email")}
        />

        <hr />

        <TextField
            name="lastname"
            label="Nom (optionnel)"
            error_message="Ce nom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
            required={false}
            invalid={invalid_fields.includes("lastname")}
        />

        <TextField
            name="firstname"
            label="Prénom (optionnel)"
            error_message="Ce prénom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
            required={false}
            invalid={invalid_fields.includes("firstname")}
        />

        <hr />

        <TextField
            name="password"
            label="Mot de passe"
            type="password"
            error_message="Ce mot de passe est invalide."
            invalid={invalid_fields.includes("password")}
        />

        <TextField
            name="password_confirm"
            label="Confirmation du mot de passe"
            type="password"
            error_message="Les mots de passe ne correspondent pas."
            invalid={passwords_not_matching}
        />

        <hr />

        <label for="terms" class="form-check-label">
            <input
                type="checkbox"
                id="terms"
                name="terms"
                class="form-check-input"
                required
            />
            J'ai lu et j'accepte les
            <a href="/terms" target="_blank"> conditions d'utilisation</a> et la
            <a href="/privacy" target="_blank">
                politique de confidentialité</a
            >.
        </label>

        <hr />

        {#if other_error}
            <div class="alert alert-danger" role="alert">
                {other_error.message}
            </div>
        {/if}

        <div class="mb-3">
            <LoadingButton
                class="btn btn-outline-primary me-2"
                type="submit"
                loading={creating.pending}
            >
                Créer le compte
            </LoadingButton>
            <a href="/users/sign-in" class="btn btn-outline-secondary me-2">
                Déjà un compte ?
            </a>
            <a href="/users/password_reset" class="btn btn-light me-2">
                Mot de passe oublié
            </a>
        </div>
    </form>
</section>

<style>
    section {
        max-width: 50rem;
    }
</style>
