<!--
@component
Read-only card of an existing sign, shown as a reference next to the creation form
when a new sign is recorded from another one.

```svelte
<SignReference sign={reference} />
```
-->

<script>
    import { SignCard } from "sign-language-widgets";
    import { to_sign_item } from "$lib/entities/sign-item.js";

    /**
     * @typedef {import('$lib/entities/lexicon-entry.js').LexiconEntry} LexiconEntry
     *
     * @typedef {Object} Props
     * @property {LexiconEntry} sign - Lexicon entry used as a reference.
     */

    /** @type {Props} */
    let { sign } = $props();

    let sign_item = $derived(to_sign_item(sign));
</script>

<h2 class="text-center">Référence</h2>

<div class="sign-reference_card">
    <SignCard src={sign_item.src} words={sign_item.words} />
</div>

<style>
    /* The card fills its panel (former `fluid` prop of the widget). */
    .sign-reference_card {
        --card-max-width: 100%;
    }
</style>
