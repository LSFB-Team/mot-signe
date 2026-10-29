<script>
    import { SignCard } from "sign-language-widgets";
    import { LexiconEntry } from "$lib/entities/lexicon-entry.js";

    /** @type{{sign: LexiconEntry}} */
    let { sign } = $props();
</script>

<h2 class="text-center">Référence</h2>

<SignCard {sign} fluid />
