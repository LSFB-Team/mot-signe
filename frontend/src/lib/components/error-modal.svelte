<script>
    import {error as error_store} from '$lib/stores/error.js'
    import {INTERNAL_SERVER_ERROR, NOT_FOUND, SERVER_NOT_RESPONDING, UNAUTHORIZED} from '$lib/errors/error-codes.js'

    let opened = $state(false)
    let message = $state('Une erreur inconnue est survenue.')
    let dialog_element = $state()
    /** @type {number[]} */
    const displayed_error_codes = [
        SERVER_NOT_RESPONDING,
        INTERNAL_SERVER_ERROR,
        NOT_FOUND,
        UNAUTHORIZED,
    ]

    error_store.subscribe(
        /**
         * @param {{message: string, code: number}} error_details
         */
        (error_details) => {
            if (error_details && displayed_error_codes.includes(error_details.code)) {
                opened = true
                message = error_details.message
            }
        },
    )

    $effect(() => {
        if (dialog_element) {
            if (opened) {
                if (!dialog_element.open) {
                    dialog_element.showModal()
                }
            } else {
                if (dialog_element.open) {
                    dialog_element.close()
                }
            }
        }
    })

    /**
     * Opens the modal dialog with a specific error message.
     * @param {string} errorMessage The message to display. Defaults if empty.
     */
    function open_modal(errorMessage = 'Une erreur inconnue est survenue.') {
        message = errorMessage
        opened = true
    }

    /**
     * Function called when we press the 'close' button of the dialog.
     */
    function handle_dialog_close() {
        opened = false
    }

    /**
     * @param {MouseEvent} event
     */
    function handle_click_outside(event) {
        if (event.target === dialog_element) {
            opened = false
        }
    }

    // Expose to parent components, so they can explicitly open the modal.
    export {open_modal}

</script>

<dialog bind:this={dialog_element}
        onclose={handle_dialog_close}
        onclick={handle_click_outside}
>
    <article>
        <h2>Une erreur est survenue</h2>
        <p>{message}</p>
        <footer>
            <form method="dialog">
                <button>Fermer</button>
            </form>
        </footer>
    </article>
</dialog>

<style>
    dialog {
        margin: 2rem auto;
        border: 1px solid #ccc;
        border-radius: .8rem;
        padding: 0;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
        min-width: 30rem;
        max-width: 90vw;
    }

    dialog::backdrop {
        background-color: rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(2px);
    }

    article {
        padding: 1.5rem;
        display: flex;
        flex-direction: column;
    }

    h2 {
        margin-top: 0;
        margin-bottom: 1rem;
        color: #d9534f; /* Bootstrap's danger color */
        font-size: 1.5rem;
    }

    p {
        margin-bottom: 1.5rem;
        line-height: 1.6;
    }

    footer {
        display: flex;
        justify-content: flex-end; /* Align button to the right */
        margin-top: auto; /* Pushes footer to bottom if article has fixed height */
    }

    button {
        padding: 0.5em 1em;
        background-color: #f0f0f0;
        border: 1px solid #ccc;
        border-radius: .4rem;
        cursor: pointer;
        transition: background-color 0.2s ease;
    }

    button:hover {
        background-color: #e0e0e0;
    }

    button:active {
        background-color: #d0d0d0;
    }
</style>