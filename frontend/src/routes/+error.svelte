<!--
@component
Error page, shown when a page can't be loaded (unknown route, `error(...)` thrown by a `load` function...).
-->

<script>
    import { page } from '$app/state'

    /**
     * @typedef {Object} Props
     * @property {App.Error} error - Error of the page (its message is safe to show).
     */

    /** @type {Props} */
    let { error } = $props()

    /** Title of the page, by HTTP status. */
    let title = $derived(page.status === 404 ? 'Page introuvable' : 'Une erreur est survenue')
</script>

<section class="error-page text-center mt-5">
    <h1>{title}</h1>
    <p class="text-secondary">Erreur {page.status}</p>
    <p>{page.status === 404 && error.message === 'Not Found' ? 'Cette page n\'existe pas.' : error.message}</p>
    <a class="btn btn-outline-primary" href="/">Retour à l'accueil</a>
</section>
