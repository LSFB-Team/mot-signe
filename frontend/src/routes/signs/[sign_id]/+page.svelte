<!--
@component
Page of a single sign: its video, its (editable) words and, for its author,
the lexicons it is shared with.
-->

<script>
    import { page } from "$app/state";
    import { goto } from "$app/navigation";
    import { onMount } from "svelte";
    import SignSharingList from "$lib/components/signs/display/one/sign-sharing-list.svelte";
    import { SignCard } from "sign-language-widgets";
    import { user } from "$lib/stores/user.js";
    import {
        add_word_to_sign,
        update_sign_word,
        delete_sign_word,
    } from "$lib/services/words.service.js";

    import { get_lexicon_entry } from "$lib/services/lexicons.service.js";
    import { to_sign_item } from "$lib/entities/sign-item.js";

    /** @typedef {import('$lib/entities/lexicon-entry.js').LexiconEntry} LexiconEntry */

    /** Id of the displayed sign, from the URL. */
    let sign_id = $derived(/** @type {string} */ (page.params.sign_id));

    /** @type {LexiconEntry | null} */
    let sign = $state(null);

    /** The sign in the shape expected by the widgets. */
    let sign_item = $derived(sign ? to_sign_item(sign) : null);

    onMount(() => {
        update_sign_data();
    });

    /**
     * Fetches the sign again, or goes back to the home page when it can't be loaded.
     */
    function update_sign_data() {
        get_lexicon_entry(sign_id)
            .then((data) => (sign = data))
            .catch(() => goto("/"));
    }

    /**
     * Adds a word to the sign.
     *
     * @param {string} text - Text of the new word.
     */
    function handle_word_added(text) {
        add_word_to_sign(sign_id, text)
            .then(() => update_sign_data())
            .catch();
    }

    /**
     * Renames a word of the sign.
     *
     * @param {string} word_id - Id of the edited word.
     * @param {string} text - New text of the word.
     */
    function handle_word_updated(word_id, text) {
        update_sign_word(sign_id, word_id, text)
            .then(() => update_sign_data())
            .catch();
    }

    /**
     * Removes a word from the sign.
     *
     * @param {string} word_id - Id of the deleted word.
     */
    function handle_word_deleted(word_id) {
        delete_sign_word(sign_id, word_id)
            .then(() => update_sign_data())
            .catch();
    }
</script>

<div class="sign-page">
    {#if sign && sign_item}
        <div class="sign-page_card">
            <SignCard
                src={sign_item.src}
                words={sign_item.words}
                editable={sign_item.editable}
                on_word_added={handle_word_added}
                on_word_updated={handle_word_updated}
                on_word_deleted={handle_word_deleted}
            />
        </div>
        {#if sign.editable && sign.author_id === $user.id}
            <div class="mt-4">
                <h3>Paramètres de partage</h3>
                <SignSharingList
                    {sign_id}
                    lexicons={sign.lexicons}
                    on_share={update_sign_data}
                    on_unshare={update_sign_data}
                ></SignSharingList>
            </div>
        {/if}
    {:else}
        <h1>Chargement...</h1>
    {/if}
</div>

<style>
    .sign-page_card {
        margin: auto;
        max-width: 80rem;
        /* The card fills its wrapper (former `fluid` prop of the widget). */
        --card-max-width: 100%;
    }
</style>
