<script>
    import { onMount } from "svelte";
    import {
        MultiSelectField,
        TagList,
        VideoImport,
        VideoRecording,
    } from "sign-language-widgets";
    import {
        get_lexicons,
        upload_new_sign,
    } from "$lib/services/lexicons.service.js";
    import { LexiconMembership } from "$lib/entities/lexicon.js";
    import { goto } from "$app/navigation";

    /**
     * @typedef SignCreationProps
     * @property {string[] | Null} words - List of words associated with the sign.
     **/

    /** @type {SignCreationProps} */
    let { words = ["Mot associé (à modifier)"] } = $props();
    let mode = $state("recording");
    let current_recording_state = $state("waiting");

    /** @type {{id: string, name: string, selected: boolean}[]} */
    let lexicon_options = $state([]);
    /** @type {{url: string, mime_type: string} | null} */
    let new_video = $state(null);

    let has_modified_words = $derived.by(() => {
        return (
            words && words.length > 0 && words[0] !== "Mot associé (à modifier)"
        );
    });

    /**
     * @param {{url: string, mime_type: string}} recorded_video
     */
    function on_new_sign(recorded_video) {
        new_video = recorded_video;
    }

    async function on_save_sign() {
        if (!new_video) {
            return;
        }
        const video_blob = await (await fetch(new_video.url)).blob();
        const lexicon_ids = lexicon_options
            .filter((lex) => lex.selected)
            .map((lex) => lex.id);
        try {
            const lexicon_entry = await upload_new_sign(
                video_blob,
                new_video.mime_type,
                words,
                lexicon_ids,
            );
            await goto("/signs/me");
        } catch (err) {
            await goto("/");
        }
    }

    /**
     * @param {number} index - Index of the updated word.
     * @param {string} new_word - New word that replace the old word at that index.
     */
    function on_update_word(index, new_word) {
        const updated_words = [...words];
        updated_words[index] = new_word;
        words = [...new Set(updated_words)];
    }

    /**
     * @param {string} new_word - New word added to the sign.
     */
    function on_new_word(new_word) {
        const updated_words = [...words, new_word];
        words = [...new Set(updated_words)];
    }

    /**
     * @param {number} index - A word is deleted from the sign.
     */
    function on_delete_word(index) {
        const updated_words = [...words];
        updated_words.splice(index, 1);
        words = [...new Set(updated_words)];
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
            .catch();
    });
</script>

<div class="sign-creation">
    <h1>Créer un nouveau signe</h1>
    <ul class="nav nav-tabs">
        <li class="nav-item">
            <!-- svelte-ignore a11y_invalid_attribute -->
            <a
                class="nav-link"
                class:active={mode === "recording"}
                href="#"
                onclick={() => (mode = "recording")}>Enregistrer</a
            >
        </li>
        <li class="nav-item">
            <!-- svelte-ignore a11y_invalid_attribute -->
            <a
                class="nav-link"
                class:active={mode === "importing"}
                href="#"
                onclick={() => (mode = "importing")}>Importer</a
            >
        </li>
    </ul>

    <div class="sign-creation_video">
        {#if mode === "recording"}
            <VideoRecording
                bind:current_state={current_recording_state}
                on_recorded={on_new_sign}
            />
        {:else if mode === "importing"}
            <VideoImport on_imported={on_new_sign} />
        {/if}
    </div>

    <div class="sign-creation_info">
        <div>
            <h3>Mots en français :</h3>
            <TagList
                editable
                on_new={on_new_word}
                on_updated={on_update_word}
                on_deleted={on_delete_word}
                texts={words}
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

    {#if !has_modified_words}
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
        <button
            class="btn btn-primary btn-lg"
            onclick={on_save_sign}
            disabled={!has_modified_words || !new_video}
        >
            Ajouter le signe
        </button>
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
