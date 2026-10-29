<script>
    import SignUpForm from "$lib/components/users/sign_up_form.svelte";

    let user_created = $state(false);
</script>

{#if user_created}
    <section>
        <div class="alert alert-success" role="alert">
            Votre compte a bien été créé. Un email de confirmation a été envoyé
            à votre adresse. N'oubliez pas de vérifier vos spams.
        </div>
        <a href="/users/validate/send" class="btn btn-outline-secondary me-2">
            Renvoyer un email de confirmation
        </a>
    </section>
{:else}
    <SignUpForm bind:user_created></SignUpForm>
{/if}
