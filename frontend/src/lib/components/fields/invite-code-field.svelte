<script>
    import { refresh_invitation_code } from "$lib/services/lexicons.service";

    /**
     * @typedef {Object} InviteCodeFieldProps
     * @property {String} invitation_code - The invitation code to be displayed.
     * @property {String} lexicon_id - The ID of the lexicon.
     */

    /** @type {InviteCodeFieldProps} */
    let { invitation_code, lexicon_id } = $props();

    $inspect(invitation_code);

    function copyToClipboard() {
        navigator.clipboard.writeText(invitation_code).then(
            () => {
                console.log("Invitation code copied to clipboard");
            },
            (err) => {
                console.error("Could not copy text: ", err);
            },
        );
    }

    function generateNewCode() {
        refresh_invitation_code(lexicon_id)
            .then((data) => {
                invitation_code = data.invitation_code;
            })
            .catch((error) => {
                console.error("Error generating new code: ", error);
            });
    }
</script>

<div class="input-group">
    <input type="text" class="form-control" disabled value={invitation_code} />
    <button
        class="btn btn-outline-primary"
        type="button"
        onclick={copyToClipboard}>Copier</button
    >
    <button
        class="btn btn-outline-primary"
        type="button"
        aria-label="Générer un nouveau code d'invitation"
        title="Générer un nouveau code d'invitation"
        onclick={generateNewCode}><i class="bi bi-arrow-repeat"></i></button
    >
</div>
