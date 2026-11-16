<script>
    import TextField from "$lib/components/fields/text-field.svelte";
    import { create_new_user } from "$lib/services/user.service";

    /** @type {HTMLFormElement} */
    let form;

    /** @type {boolean} */
    let { user_created = $bindable(false) } = $props();

    async function submit_signup_form(event) {
        reset_form_error(form);
        const formData = new FormData(form);
        const username = formData.get("username")?.toString();
        const email = formData.get("email")?.toString();
        const firstname = formData.get("firstname")?.toString();
        const lastname = formData.get("lastname")?.toString();

        const password = formData.get("password")?.toString();
        const password_confirm = formData.get("password_confirm")?.toString();

        if (frontend_error(password, password_confirm)) return;

        try {
            await create_new_user(
                username,
                email,
                lastname,
                firstname,
                password,
            );

            user_created = true;
            form.reset();
        } catch (error) {
            console.log("Error creating user", error.status);
            if (error.status === 422) {
                error.details.forEach((error_detail) => {
                    const field = form.querySelector(`#${error_detail.loc[1]}`);
                    if (field) {
                        field.classList.add("is-invalid");
                    }
                });
            } else if (error.status === 406) {
                const field = form.querySelector("#email");
                if (field) {
                    field.classList.add("is-invalid");
                }
            } else if (error.status === 400) {
                const field = form.querySelector("#username");
                if (field) {
                    field.classList.add("is-invalid");
                }
            }
        }
    }

    /**
     * @param {HTMLFormElement} form
     */
    function reset_form_error(form) {
        let components = form.querySelectorAll(".is-invalid");
        components.forEach((component) => {
            component.classList.remove("is-invalid");
        });
    }

    /**
     * @param {String} password
     * @param {String} password_confirm
     */
    function frontend_error(password, password_confirm) {
        let error_in_form = false;

        if (password !== password_confirm) {
            error_in_form = true;
            form.querySelector("#password_confirm").classList.add("is-invalid");
        }

        return error_in_form;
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
        />

        <TextField
            name="email"
            label="Adresse email"
            error_message="L'adresse email est invalide. Peut-être est-elle déjà utilisée par un autre compte."
            type="email"
        />

        <hr />

        <TextField
            name="lastname"
            label="Nom (optionnel)"
            error_message="Ce nom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
            required={false}
        />

        <TextField
            name="firstname"
            label="Prénom (optionnel)"
            error_message="Ce prénom est invalide. Vérifiez que celui-ci contient bien entre 3 et 50 caractères valides."
            required={false}
        />

        <hr />

        <TextField
            name="password"
            label="Mot de passe"
            type="password"
            error_message="Ce mot de passe est invalide."
        />

        <TextField
            name="password_confirm"
            label="Confirmation du mot de passe"
            type="password"
            error_message="Les mots de passe ne correspondent pas."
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

        <div class="mb-3">
            <button class="btn btn-outline-primary me-2" type="submit">
                Créer le compte
            </button>
            <a href="/users/sign-in" class="btn btn-outline-secondary me-2">
                Déjà un compte ?
            </a>
            <a href="/" class="btn btn-light me-2"> Mot de passe oublié </a>
        </div>
    </form>
</section>

<style>
    section {
        max-width: 50rem;
    }
</style>
