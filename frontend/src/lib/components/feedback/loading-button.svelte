<!--
@component
Button showing that its action is running: while `loading`, it is disabled (no double submission),
shows a spinner and, optionally, another text. Other attributes (`class`, `type`, `onclick`...) are passed to the `<button>`.

```svelte
<LoadingButton class="btn btn-primary" type="submit" loading={submit.pending} loading_text="Envoi...">
    Envoyer
</LoadingButton>
```
-->

<script>
    /**
     * @typedef {Object} OwnProps
     * @property {import('svelte').Snippet} children - Content of the button.
     * @property {boolean} [loading=false] - If true, the action is running: the button is disabled and shows a spinner.
     * @property {string | undefined} [loading_text] - Text replacing the content while loading.
     *
     * @typedef {OwnProps & Omit<import('svelte/elements').HTMLButtonAttributes, 'children'>} Props
     */

    /** @type {Props} */
    let { children, loading = false, loading_text, disabled = false, ...attributes } = $props()
</script>

<button {...attributes} disabled={disabled || loading} aria-busy={loading}>
    {#if loading}
        <span class="spinner-border spinner-border-sm" aria-hidden="true"></span>
    {/if}
    {#if loading && loading_text}
        {loading_text}
    {:else}
        {@render children()}
    {/if}
</button>
