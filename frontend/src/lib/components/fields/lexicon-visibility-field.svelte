<script>
    import { switch_lexicon_to_private } from "$lib/services/lexicons.service";
    import ConfirmModal from "$lib/components/navigation/confirm_modal.svelte";

    let { lexicon_id } = $props();
    let form_state = $state("in_progress");
    let delete_lexicon_modal = $state();

    function handle_delete_confirmation() {
        if (delete_lexicon_modal) {
            delete_lexicon_modal.open_modal(
                "Rendre le lexique privé",
                "Êtes-vous certain de vouloir rendre ce lexique privé ?",
                make_private,
            );
        }
    }

    function make_private() {
        switch_lexicon_to_private(lexicon_id)
            .then(() => {
                form_state = "success";
            })
            .catch((error) => {
                console.error(error);
                form_state = "error";
            });
    }
</script>

<div class="mt-4">
    <ConfirmModal bind:this={delete_lexicon_modal}></ConfirmModal>
    <h2>Visibilité du lexique</h2>
    <div class="alert alert-warning" role="alert">
        Votre lexique est public. Cela signifie que n'importe quel utilisateur
        connecté ou non peut le consulter et accéder à son contenu.
    </div>
    <div class="alert alert-danger" role="alert">
        Attention, si vous le rendez privé, vous devrez faire appel à un
        administrateur pour le rendre public à nouveau.
    </div>
    <button class="btn btn-outline-danger" onclick={handle_delete_confirmation}
        >Rendre mon lexique privé</button
    >

    {#if form_state === "success"}
        <div class="alert alert-success mt-4" role="alert">
            Votre lexique est maintenant privé.
        </div>
    {:else if form_state === "error"}
        <div class="alert alert-danger mt-4" role="alert">
            Vous n'avez pas les droits de rendre le lexique privé.
        </div>
    {/if}
</div>
