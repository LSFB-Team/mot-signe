<script>
    import { page } from "$app/state";

    import NeedAuthentication from "$lib/components/need-authentication.svelte";
    import SignCreation from "$lib/components/sign-creation.svelte";
    import SignReference from "$lib/components/sign-reference.svelte";

    import { get_lexicon_entry } from "$lib/services/lexicons.service.js";
    import { LexiconEntry } from "$lib/entities/lexicon-entry.js";

    let reference_id = $derived(page.url.searchParams.get("reference_id"));
    /** @type {LexiconEntry | null} */
    let reference = $state(null);

    /** @type {string[]} */
    let words = $derived.by(() => {
        if (!reference) {
            return ["Mot associé (à modifier)"];
        }
        return reference.words.map((word) => word.word);
    });

    $effect(() => {
        if (reference_id) {
            get_lexicon_entry(reference_id).then(
                (entry) => (reference = entry),
            );
        }
    });
</script>

<NeedAuthentication>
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
