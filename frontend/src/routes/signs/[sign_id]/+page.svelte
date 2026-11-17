<!--
@component
Page of a single sign: its video, its (editable) words and, for its author,
the lexicons it is shared with.
-->

<script>
    import { page } from "$app/state";
    import { onMount } from "svelte";
    import SignSharingList from "$lib/components/signs/display/one/sign-sharing-list.svelte";
    import TaskStatus from "$lib/components/feedback/task-status.svelte";
    import { SignCard } from "sign-language-widgets";
    import { user } from "$lib/stores/user.js";
    import {
        add_word_to_sign,
        update_sign_word,
        delete_sign_word,
    } from "$lib/services/words.service.js";

    import { get_lexicon_entry } from "$lib/services/lexicons.service.js";
    import { to_sign_item } from "$lib/entities/sign-item.js";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import { report_error } from "$lib/errors/report-error.js";

    /** Id of the displayed sign, from the URL. */
    let sign_id = $derived(/** @type {string} */ (page.params.sign_id));

    /** Loading of the sign: its errors (e.g. not found) are shown on the page. */
    const sign_loading = new AsyncTask(get_lexicon_entry, { report: false });

    let sign = $derived(sign_loading.result);

    /** The sign in the shape expected by the widgets. */
    let sign_item = $derived(sign ? to_sign_item(sign) : null);

    onMount(() => {
        update_sign_data();
    });

    /**
     * Fetches the sign again.
     */
    function update_sign_data() {
        sign_loading.run(sign_id);
    }

    /**
     * Runs an action modifying the sign, then fetches it again
     * (also on failure, so that the page matches the server again).
     *
     * @param {() => Promise<unknown>} action - Call to a service.
     */
    async function update_then_refresh(action) {
        try {
            await action();
        } catch (error) {
            report_error(error);
        }
        update_sign_data();
    }

    /**
     * Adds a word to the sign.
     *
     * @param {string} text - Text of the new word.
     */
    function handle_word_added(text) {
        update_then_refresh(() => add_word_to_sign(sign_id, text));
    }

    /**
     * Renames a word of the sign.
     *
     * @param {string} word_id - Id of the edited word.
     * @param {string} text - New text of the word.
     */
    function handle_word_updated(word_id, text) {
        update_then_refresh(() => update_sign_word(sign_id, word_id, text));
    }

    /**
     * Removes a word from the sign.
     *
     * @param {string} word_id - Id of the deleted word.
     */
    function handle_word_deleted(word_id) {
        update_then_refresh(() => delete_sign_word(sign_id, word_id));
    }
</script>

<div class="sign-page">
    <!-- Refreshes after an edit don't show the spinner: the card would move. -->
    {#if !sign || sign_loading.error}
        <TaskStatus
            task={sign_loading}
            loading_text="Chargement du signe..."
            on_retry={update_sign_data}
        />
    {/if}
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
        {#if sign.editable && sign.author_id === $user?.id}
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
