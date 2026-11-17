<script>
    import { page } from "$app/state";

    import NeedAuthentication from "$lib/components/need-authentication.svelte";
    import SignCreation from "$lib/components/sign-creation.svelte";
    import SignReference from "$lib/components/sign-reference.svelte";

    import TaskStatus from "$lib/components/feedback/task-status.svelte";

    import { get_lexicon_entry } from "$lib/services/lexicons.service.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";

    /** Id of the sign used as a reference, from the URL (optional). */
    let reference_id = $derived(page.url.searchParams.get("reference_id"));

    /** Loading of the reference sign: its errors are shown above the form, which stays usable. */
    const reference_loading = new AsyncTask(get_lexicon_entry, { report: false });

    let reference = $derived(reference_id ? reference_loading.result : undefined);

    /** @type {string[]} */
    let words = $derived.by(() => {
        if (!reference) {
            return ["Mot associé (à modifier)"];
        }
        return reference.words.map(({ word }) => word);
    });

    $effect(() => {
        if (reference_id) {
            reference_loading.run(reference_id);
        }
    });
</script>

<NeedAuthentication>
    {#if reference_id}
        <TaskStatus
            task={reference_loading}
            loading_text="Chargement du signe de référence..."
            on_retry={() => reference_id && reference_loading.run(reference_id)}
        />
    {/if}
    <div class="new-sign_page">
        {#if reference}
            <div class="new-sign_panel new-sign_reference">
                <SignReference sign={reference} />
            </div>
        {/if}
        <div class="new-sign_panel new-sign_creation">
            <SignCreation {words} />
        </div>
    </div>
</NeedAuthentication>

<style>
    .new-sign_page {
        display: flex;
        justify-content: center;
        flex-wrap: wrap;
        gap: 2rem;
    }

    .new-sign_panel {
        flex-grow: 1;
        min-width: 26rem;
    }

    .new-sign_reference {
        max-width: 40rem;
    }

    .new-sign_creation {
        max-width: 80rem;
    }
</style>
