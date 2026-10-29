<script>
    import { SignCard } from "sign-language-widgets";
    import { LexiconEntry } from "$lib/entities/lexicon-entry.js";
    import { onMount } from "svelte";

    let { id, url, mime_type, words } = $props();

    let card_data = $derived.by(() => {
        if (words === undefined) {
            return null;
        }
        const words = words.map(
            /** @param {{word: string}} args */ ({ word }) => word,
        );
        return { id, url, mime_type, words };
    });

    /**
     * @param {string} sign_id
     * @param {string} new_word
     */
    function on_new_word(sign_id, new_word) {
        console.log("on_new_word");
    }

    function on_updated_word() {
        console.log("Word updated");
    }
</script>

<div class="entry-page">
    <h1>Modifier le signe</h1>
    <div class="entry-page_content">
        <div class="entry-page_preview">
            <SignCard sign={card_data} {on_new_word} {on_updated_word} fluid />
        </div>
    </div>
</div>
