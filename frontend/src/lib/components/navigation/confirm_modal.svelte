<script>
    import Modal from './modal.svelte'

    /**
     * @type {{
     *     children?: *,
     * }}
     */
    let {children} = $props()
    let modal = $state()
    let title = $state("Confirmation")
    let message = $state("Confirmez-vous votre action ?")
    let callback = $state()

    /**
     * @param {string} new_title
     * @param {string} new_message
     * @param {Function} confirm_callback
     */
    function open_modal(new_title, new_message, confirm_callback) {
        if (modal) {
            title = new_title
            message = new_message
            callback = confirm_callback
            modal.open_modal()
        }
    }

    function close_modal() {
        if (modal) {
            modal.close_modal()
        }
    }

    function on_confirm() {
        callback?.()
        close_modal()
    }

    export {open_modal, close_modal}
</script>

<Modal bind:this={modal} close_button={false}>
    <h1>{title}</h1>
    <hr>
    <p>{message}</p>
    {@render children?.()}
    <footer>
        <button class="btn btn-success" onclick={on_confirm}>Confirmer</button>
        <button class="btn btn-outline-secondary" onclick={close_modal}>Annuler</button>
    </footer>
</Modal>

<style>
    footer {
        display: flex;
        justify-content: flex-end;
        gap: 1rem;
    }
</style>
