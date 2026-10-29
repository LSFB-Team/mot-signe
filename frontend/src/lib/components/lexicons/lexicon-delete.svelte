<script>
    import { goto } from "$app/navigation";
    import { delete_lexicon } from "$lib/services/lexicons.service.js";
    import ConfirmModal from "$lib/components/navigation/confirm_modal.svelte";

    function handle_permission() {}

    function handle_delete_lexicon() {
        if (delete_lexicon_modal) {
            delete_lexicon_modal.open_modal(
                "Supprimer le lexique",
                "Êtes-vous certain de vouloir supprimer ce lexique ?",
                call_delete_lexicon,
            );
        }
    }

    function call_delete_lexicon() {
        delete_lexicon(lexicon_id)
            .then(() => {
                goto("/lexicons/me");
            })
            .catch((error) => {
                console.error("Error deleting lexicon: ", error);
            });
    }

    /***@type {String} lexicon_id*/
    let { lexicon_id } = $props();

    let delete_lexicon_modal = $state();
</script>

<div class="delete-lexicon mt-4">
    <ConfirmModal bind:this={delete_lexicon_modal}></ConfirmModal>
    <h2>Supprimer le lexique</h2>
    <div class="alert alert-danger" role="alert">
        La supression d'un lexique est définitive et irréversible.
    </div>

    <button
        class="btn btn-danger"
        type="button"
        aria-label="Supprimer le lexique"
        title="Supprimer le lexique"
        onclick={handle_delete_lexicon}>Supprimer ce lexique</button
    >
</div>
