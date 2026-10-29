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
    import { LexiconEntry } from "$lib/entities/lexicon-entry.js";

    let sign_id = $derived(page.params.sign_id);

    /** @type {LexiconEntry | null} */
    let sign = $state(null);

    onMount(() => {
        update_sign_data();
    });

    function update_sign_data() {
        get_lexicon_entry(sign_id)
            .then((data) => (sign = data))
            .catch(() => goto("/"));
    }

    /**
     * @param {string} sign_id
     * @param {string} new_word
     */
    function handle_new_word(sign_id, new_word) {
        add_word_to_sign(sign_id, new_word)
            .then(() => update_sign_data())
            .catch();
    }

    /**
     * @param {string} sign_id
     * @param {string} word_id
     * @param {string} new_word
     */
    function handle_word_update(sign_id, word_id, new_word) {
        update_sign_word(sign_id, word_id, new_word)
            .then(() => update_sign_data())
            .catch();
    }

    /**
     * @param {string} sign_id
     * @param {string} word_id
     */
    function handle_word_deletion(sign_id, word_id) {
        delete_sign_word(sign_id, word_id)
            .then(() => update_sign_data())
            .catch();
    }
</script>

<div class="sign-page">
    {#if sign}
        <div class="sign-page_card">
            <SignCard
                    {sign}
                    on_updated_word={handle_word_update}
                    on_deleted_word={handle_word_deletion}
                    on_new_word={handle_new_word}
                    fluid={true}
            ></SignCard>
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
        margin:auto;
        max-width: 80rem;
    }
</style>
