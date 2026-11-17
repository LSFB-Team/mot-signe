<!--
@component
Root layout: navigation bar, notifications and the safety nets catching the errors no component handled.
-->

<script>
    import 'sign-language-widgets/global.css'
    import '../app.css'
    import Navbar from '$lib/components/navigation/navbar.svelte'
    import Notification from '$lib/components/notification.svelte'
    import { onMount } from 'svelte'
    import { try_auto_login } from '$lib/services/login.service.js'
    import { report_error } from '$lib/errors/report-error.js'

    let { children } = $props()

    onMount(() => {
        try_auto_login()
    })

    /**
     * Last resort for the promises rejected without a handler: the user is told something failed.
     *
     * @param {PromiseRejectionEvent} event
     */
    function handle_unhandled_rejection(event) {
        event.preventDefault()
        report_error(event.reason)
    }
</script>

<svelte:window onunhandledrejection={handle_unhandled_rejection} />

<Navbar />

<Notification />

<main>
    <div class="container mt-4">
        <svelte:boundary onerror={(error) => console.error(error)}>
            {@render children()}

            {#snippet failed(_error, reset)}
                <div class="alert alert-danger text-center" role="alert">
                    <p>Une erreur inattendue est survenue sur cette page.</p>
                    <button type="button" class="btn btn-outline-danger" onclick={reset}>Réessayer</button>
                    <a class="btn btn-link" href="/">Retour à l'accueil</a>
                </div>
            {/snippet}
        </svelte:boundary>
    </div>
</main>

<style>
    main {
        position: relative;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
    }

    div {
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        min-height: 100%;
    }
</style>
