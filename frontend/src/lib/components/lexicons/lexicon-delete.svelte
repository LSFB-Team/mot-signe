<script>
    import { goto } from "$app/navigation";
    import { delete_lexicon } from "$lib/services/lexicons.service.js";
    import ConfirmModal from "$lib/components/navigation/confirm_modal.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /**
     * @typedef {Object} Props
     * @property {string} lexicon_id - Id of the lexicon to delete.
     */

    /** @type {Props} */
    let { lexicon_id } = $props();

    /** @type {ConfirmModal | undefined} */
    let delete_lexicon_modal = $state();

    /** Deletion of the lexicon: failures are notified. */
    const deleting = new AsyncTask(delete_lexicon);

    /**
     * Asks for a confirmation, then deletes the lexicon.
     */
    function handle_delete_lexicon() {
        delete_lexicon_modal?.open_modal(
            "Supprimer le lexique",
            "Êtes-vous certain de vouloir supprimer ce lexique ?",
            call_delete_lexicon,
        );
    }

    /**
     * Deletes the lexicon, then goes to the lexicons of the user.
     */
    async function call_delete_lexicon() {
        if (await deleting.run(lexicon_id)) {
            await goto("/lexicons/me");
        }
    }
</script>

<div class="delete-lexicon mt-4">
    <ConfirmModal bind:this={delete_lexicon_modal}></ConfirmModal>
    <h2>Supprimer le lexique</h2>
    <div class="alert alert-danger" role="alert">
        La supression d'un lexique est définitive et irréversible.
    </div>

    <LoadingButton
        class="btn btn-danger"
        type="button"
        title="Supprimer le lexique"
        loading={deleting.pending}
        onclick={handle_delete_lexicon}>Supprimer ce lexique</LoadingButton
    >
</div>
