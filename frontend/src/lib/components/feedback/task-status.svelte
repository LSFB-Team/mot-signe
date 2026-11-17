<!--
@component
Status of an `AsyncTask` loading data: a spinner while it runs, its error (with a retry button) when it fails,
nothing otherwise. The loaded content stays rendered by the parent.

```svelte
<script>
    const members = new AsyncTask(get_lexicon_members, { report: false })
    onMount(() => members.run(lexicon_id))
</script>

<TaskStatus task={members} loading_text="Chargement des membres..." on_retry={() => members.run(lexicon_id)} />
{#if members.result}...{/if}
```
-->

<script>
    /**
     * @typedef {Object} Props
     * @property {import('$lib/utils/async-task.svelte.js').AsyncTask<any, any>} task - Task whose status is shown.
     * @property {string} [loading_text='Chargement...'] - Text shown while the task runs.
     * @property {() => void} [on_retry] - Called by the "Réessayer" button (no button without it).
     */

    /** @type {Props} */
    let { task, loading_text = 'Chargement...', on_retry } = $props()
</script>

{#if task.pending}
    <div class="task-status text-secondary" role="status">
        <span class="spinner-border spinner-border-sm" aria-hidden="true"></span>
        {loading_text}
    </div>
{:else if task.error}
    <div class="task-status alert alert-danger" role="alert">
        <span>{task.error.message}</span>
        {#if on_retry}
            <button type="button" class="btn btn-sm btn-outline-danger" onclick={on_retry}>Réessayer</button>
        {/if}
    </div>
{/if}

<style>
    .task-status {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 1rem;
        margin: 1rem 0;
    }
</style>
