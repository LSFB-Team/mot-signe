<!--
@component
Preview of a sign whose words can be edited.

NOTE: this component is currently not used anywhere and its callbacks are placeholders.

```svelte
<UpdateSignWords url={entry.url} words={entry.words} />
```
-->

<script>
    import { SignCard } from "sign-language-widgets";
    import { to_tag_items } from "$lib/entities/sign-item.js";

    /**
     * @typedef {Object} Props
     * @property {string} url - URL of the video of the sign.
     * @property {{id: string, word: string}[] | undefined} [words] - Words of the sign.
     */

    /** @type {Props} */
    let { url, words } = $props();

    /** Words in the shape expected by the widgets. */
    let tags = $derived(to_tag_items(words ?? []));

    /**
     * @param {string} text - Text of the new word.
     */
    function on_word_added(text) {
        console.log("on_word_added", text);
    }

    /**
     * @param {string} word_id - Id of the edited word.
     * @param {string} text - New text of the word.
     */
    function on_word_updated(word_id, text) {
        console.log("on_word_updated", word_id, text);
    }
</script>

<div class="entry-page">
    <h1>Modifier le signe</h1>
    <div class="entry-page_content">
        <div class="entry-page_preview">
            <SignCard src={url} words={tags} editable {on_word_added} {on_word_updated} />
        </div>
    </div>
</div>

<style>
    /* The card fills its wrapper (former `fluid` prop of the widget). */
    .entry-page_preview {
        --card-max-width: 100%;
    }
</style>
