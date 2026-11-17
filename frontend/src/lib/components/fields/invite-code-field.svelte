<!--
@component
Invitation code of a lexicon, with buttons to copy it and to generate a new one. The results are notified.

```svelte
<InviteCodeField invitation_code={lexicon.invitation_code} lexicon_id={lexicon.id} />
```
-->

<script>
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { refresh_invitation_code } from "$lib/services/lexicons.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import { notifications } from "$lib/stores/notifications.js";
    import { report_error } from "$lib/errors/report-error.js";
    import { AppError } from "$lib/errors/app-error.js";

    /**
     * @typedef {Object} Props
     * @property {string} invitation_code - The invitation code to be displayed.
     * @property {string} lexicon_id - The ID of the lexicon.
     */

    /** @type {Props} */
    let { invitation_code, lexicon_id } = $props();

    /** Generation of a new code: failures are notified. */
    const refreshing = new AsyncTask(refresh_invitation_code);

    /** Displayed code: the generated one, else the one given by the parent. */
    let code = $derived(refreshing.result?.invitation_code ?? invitation_code);

    /**
     * Copies the code to the clipboard (may be refused by the browser, e.g. outside HTTPS).
     */
    async function copy_to_clipboard() {
        try {
            await navigator.clipboard.writeText(code);
            notifications.add("Code d'invitation copié !", "success");
        } catch (error) {
            report_error(
                new AppError(
                    "Impossible de copier le code : sélectionnez-le et copiez-le manuellement.",
                    { cause: error },
                ),
            );
        }
    }
</script>

<div class="input-group">
    <!-- Read-only rather than disabled: the code stays selectable if the copy fails. -->
    <input type="text" class="form-control" readonly value={code} />
    <button
        class="btn btn-outline-primary"
        type="button"
        onclick={copy_to_clipboard}>Copier</button
    >
    <LoadingButton
        class="btn btn-outline-primary"
        type="button"
        aria-label="Générer un nouveau code d'invitation"
        title="Générer un nouveau code d'invitation"
        loading={refreshing.pending}
        onclick={() => refreshing.run(lexicon_id)}
        ><i class="bi bi-arrow-repeat"></i></LoadingButton
    >
</div>
