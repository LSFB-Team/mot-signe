<!--
@component
Form creating a new sign: a video (recorded with the webcam or imported from a file),
its French words and the private lexicons it is added to.
Once saved, the user is redirected to their signs.

```svelte
<SignCreation words={["bonjour"]} />
```
-->

<script>
    import { onMount } from "svelte";
    import {
        MediaCard,
        MultiSelectField,
        TagList,
        VideoImporter,
        VideoRecorder,
    } from "sign-language-widgets";
    import {
        get_lexicons,
        upload_new_sign,
    } from "$lib/services/lexicons.service.js";
    import { goto } from "$app/navigation";
    import LoadingButton from "$lib/components/feedback/loading-button.svelte";
    import { AsyncTask } from "$lib/utils/async-task.svelte.js";
    import { report_error } from "$lib/errors/report-error.js";

    /**
     * @typedef {import('sign-language-widgets').TagItem} TagItem
     * @typedef {import('sign-language-widgets').MultiSelectOption} MultiSelectOption
     * @typedef {import('$lib/entities/lexicon.js').LexiconMembership} LexiconMembership
     *
     * @typedef {'recording' | 'importing'} CreationMode - How the video is provided.
     * @typedef {'idle' | 'countdown' | 'recording' | 'recorded'} RecordingStatus - Step of the `VideoRecorder`.
     *
     * @typedef {Object} Props
     * @property {string[]} [words] - Initial words associated with the sign.
     */

    /** Placeholder word: the sign can't be saved until it is replaced. */
    const DEFAULT_WORD = "Mot associé (à modifier)";

    /** @type {Props} */
    let { words = [DEFAULT_WORD] } = $props();

    /** @type {CreationMode} */
    let mode = $state("recording");
    /** @type {RecordingStatus} */
    let recording_status = $state("idle");

    /**
     * Video recorded with the webcam.
     * @type {Blob | undefined}
     */
    let recorded_video = $state();
    /**
     * Video imported from a file (`undefined` when the user removes it).
     * @type {File | undefined}
     */
    let imported_video = $state();

    /**
     * Video that will be uploaded, according to the current mode.
     * A recording is only kept while the recorder shows it (not while re-recording).
     * @type {Blob | undefined}
     */
    let new_video = $derived.by(() => {
        if (mode === "importing") {
            return imported_video;
        }
        return recording_status === "recorded" ? recorded_video : undefined;
    });

    /**
     * Words of the sign, as tags. Seeded from the `words` prop, and seeded again
     * when it changes (e.g. once the reference sign is loaded); edited locally afterwards.
     * @type {TagItem[]}
     */
    let tags = $derived(
        words.map((text) => ({ id: crypto.randomUUID(), text })),
    );

    /** @type {MultiSelectOption[]} */
    let lexicon_options = $state([]);

    /** Upload of the sign: its error is shown above the save button. */
    const upload = new AsyncTask(upload_new_sign, { report: false });

    let has_modified_words = $derived(
        tags.length > 0 && tags[0].text !== DEFAULT_WORD,
    );

    /**
     * Switches between recording and importing, dropping the current recording.
     *
     * @param {MouseEvent} event - Click on a tab.
     * @param {CreationMode} new_mode - Selected mode.
     */
    function select_mode(event, new_mode) {
        event.preventDefault();
        if (new_mode === mode) {
            return;
        }
        mode = new_mode;
        recording_status = "idle";
        recorded_video = undefined;
    }

    /**
     * Tells whether a word is already associated with the sign (ignoring case).
     *
     * @param {string} text - Text to look for.
     * @param {string} [ignored_id] - Id of a tag left out of the search (the edited one).
     * @returns {boolean}
     */
    function has_word(text, ignored_id) {
        const lowered = text.toLowerCase();
        return tags.some(
            (tag) => tag.id !== ignored_id && tag.text.toLowerCase() === lowered,
        );
    }

    /**
     * @param {string} text - New word added to the sign.
     */
    function on_word_added(text) {
        if (has_word(text)) {
            return;
        }
        tags = [...tags, { id: crypto.randomUUID(), text }];
    }

    /**
     * @param {string} id - Id of the edited word.
     * @param {string} text - New text of the word.
     */
    function on_word_updated(id, text) {
        if (has_word(text, id)) {
            return;
        }
        tags = tags.map((tag) => (tag.id === id ? { id, text } : tag));
    }

    /**
     * @param {string} id - Id of the word removed from the sign.
     */
    function on_word_deleted(id) {
        tags = tags.filter((tag) => tag.id !== id);
    }

    /**
     * Logs an error of the video widgets (camera refused, recording failure...):
     * the widget already shows a message to the user.
     *
     * @param {unknown} error
     */
    function on_video_error(error) {
        console.error(error);
    }

    /**
     * Uploads the new sign, then goes to the signs of the user.
     * On failure, the user stays on the form (keeping the video) and sees the error.
     */
    async function on_save_sign() {
        if (!new_video) {
            return;
        }
        const lexicon_ids = lexicon_options
            .filter((lex) => lex.selected)
            .map((lex) => lex.id);
        // Recorded videos have types such as "video/webm;codecs=vp9": keep the bare MIME type.
        const mime_type = new_video.type.split(";")[0];
        const uploaded = await upload.run(
            new_video,
            mime_type,
            tags.map((tag) => tag.text),
            lexicon_ids,
        );
        if (uploaded) {
            await goto("/signs/me");
        }
    }

    onMount(() => {
        get_lexicons()
            .then((lexicon_memberships) => {
                lexicon_options = lexicon_memberships
                    .filter(
                        /** @param {LexiconMembership} lex_mem */
                        (lex_mem) => !lex_mem.lexicon.is_public,
                    )
                    .map(
                        /** @param {LexiconMembership} lex_mem */
                        (lex_mem) => {
                            const { id, name } = lex_mem.lexicon;
                            return { id, name, selected: false };
                        },
                    );
            })
            .catch(report_error);
    });
</script>

<div class="sign-creation">
    <h1>Créer un nouveau signe</h1>
    <ul class="nav nav-tabs">
        <li class="nav-item">
            <!-- svelte-ignore a11y_invalid_attribute -->
            <a
                class={["nav-link", { active: mode === "recording" }]}
                href="#"
                onclick={(event) => select_mode(event, "recording")}
                >Enregistrer</a
            >
        </li>
        <li class="nav-item">
            <!-- svelte-ignore a11y_invalid_attribute -->
            <a
                class={["nav-link", { active: mode === "importing" }]}
                href="#"
                onclick={(event) => select_mode(event, "importing")}
                >Importer</a
            >
        </li>
    </ul>

    <div class="sign-creation_video">
        <MediaCard fluid highlighted={recording_status === "recording"}>
            {#snippet media()}
                {#if mode === "recording"}
                    <VideoRecorder
                        bind:status={recording_status}
                        on_recorded={(blob) => (recorded_video = blob)}
                        on_error={on_video_error}
                    />
                {:else}
                    <VideoImporter bind:file={imported_video} />
                {/if}
            {/snippet}
        </MediaCard>
    </div>

    <div class="sign-creation_info">
        <div>
            <h3>Mots en français :</h3>
            <TagList
                editable
                {tags}
                on_added={on_word_added}
                on_updated={on_word_updated}
                on_deleted={on_word_deleted}
            />
        </div>
        <div>
            <h3>Ajouter aux lexiques :</h3>
            <MultiSelectField
                default_text="Tous les lexiques"
                id="lexicon_sharing"
                bind:options={lexicon_options}
                search_placeholder="Nom du lexique..."
            />
        </div>
    </div>

    {#if upload.error}
        <div class="alert alert-danger" role="alert">
            Le signe n'a pas pu être ajouté : {upload.error.message}
        </div>
    {:else if !has_modified_words}
        <div class="alert alert-danger" role="alert">
            Vous devez définir un (ou plusieurs) mot associés au signe !
        </div>
    {:else}
        <div class="alert alert-info" role="alert">
            Vérifiez bien les informations du signe avant de le sauvegarder !
        </div>
    {/if}

    <hr />

    <div class="sign-creation_actions">
        <LoadingButton
            type="button"
            class="btn btn-primary btn-lg"
            onclick={on_save_sign}
            disabled={!has_modified_words || !new_video}
            loading={upload.pending}
            loading_text="Envoi du signe..."
        >
            Ajouter le signe
        </LoadingButton>
        <a class="btn btn-outline-secondary btn-lg" href="/signs/me">Annuler</a>
    </div>
</div>

<style>
    .sign-creation {
        width: 100%;
        max-width: 100rem;
    }

    .sign-creation_video {
        padding: 1rem;
    }

    .sign-creation_info {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        gap: 2rem;
        padding: 1rem;
    }

    .sign-creation_actions {
        padding: 1rem 2rem;
        font-size: 2rem;
    }
</style>
