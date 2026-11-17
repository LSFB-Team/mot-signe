<script>
    import { switch_lexicon_to_private } from "$lib/services/lexicons.service.js";
    import ConfirmModal from "$lib/components/navigation/confirm_modal.svelte";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /**
     * @typedef {Object} Props
     * @property {string} lexicon_id - Id of the public lexicon.
     */

    /** @type {Props} */
    let { lexicon_id } = $props();

    /** @type {ConfirmModal | undefined} */
    let make_private_modal = $state();

    /** Switch to private: its errors are shown below the button. */
    const switching = new AsyncTask(switch_lexicon_to_private, { report: false });
    /** @type {boolean} True once the lexicon is private. */
    let done = $state(false);

    /**
     * Asks for a confirmation, then makes the lexicon private.
     */
    function handle_make_private_confirmation() {
        make_private_modal?.open_modal(
            "Rendre le lexique privé",
            "Êtes-vous certain de vouloir rendre ce lexique privé ?",
            make_private,
        );
    }

    /**
     * Makes the lexicon private.
     */
    async function make_private() {
        done = await switching.run(lexicon_id);
    }
</script>

<div class="mt-4">
    <ConfirmModal bind:this={make_private_modal}></ConfirmModal>
    <h2>Visibilité du lexique</h2>
    <div class="alert alert-warning" role="alert">
        Votre lexique est public. Cela signifie que n'importe quel utilisateur
        connecté ou non peut le consulter et accéder à son contenu.
    </div>
    <div class="alert alert-danger" role="alert">
        Attention, si vous le rendez privé, vous devrez faire appel à un
        administrateur pour le rendre public à nouveau.
    </div>
    <LoadingButton
        type="button"
        class="btn btn-outline-danger"
        loading={switching.pending}
        onclick={handle_make_private_confirmation}
        >Rendre mon lexique privé</LoadingButton
    >

    {#if done}
        <div class="alert alert-success mt-4" role="alert">
            Votre lexique est maintenant privé.
        </div>
    {:else if switching.error}
        <div class="alert alert-danger mt-4" role="alert">
            {switching.error.message}
        </div>
    {/if}
</div>
