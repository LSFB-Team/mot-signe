<script>
    import SignPreview from '../sign-preview.svelte'
    import Header from '../text/header.svelte'
    import RecordingConfirmationActions from '../recording/recording-confirmation-actions.svelte'
    import RecordingWordTags from '../words/recording-word-tags.svelte'
    import RecordingLexiconsChoice from '../recording/recording-lexicons-choice.svelte'
    import {get_current_recording_entry} from '../../services/lexical_entries.js'
    import {save_new_translation} from '../../services/translations.js'
    import {current_panel} from '../../stores/panel.js'

    /** @type {import('../../entities/lexical_entry.js').LexicalEntry} */
    let entry = $state(get_current_recording_entry())
    let lexicon_choices = $state()
    let words = $state([...entry.words.map(w => w.word)])

    function handle_confirm_recording() {
        const lexicon_ids = lexicon_choices?.get_selected_lexicon_ids()
        save_new_translation(entry, lexicon_ids, words)
            .then(() => (current_panel.set("translation")))
            .catch()
    }
</script>

<div class="mosi-recording-confirmation-panel">
    <Header>Confirmation du nouveau signe</Header>

    <SignPreview {entry}/>

    <RecordingWordTags bind:words={words}/>

    <RecordingLexiconsChoice bind:this={lexicon_choices}/>

    <p class="mosi-recording-confirmation_text">
        Confirmez-vous que vous voulez sauvegarder ce signe ? Celui-ci apparaitra dans les résultats de vos recherches
        ainsi que dans les lexiques sélectionnés.
    </p>

    <RecordingConfirmationActions on_confirm={handle_confirm_recording}/>
</div>

<style>
    .mosi-recording-confirmation-panel {
        width: 100%;
    }

    .mosi-recording-confirmation_text {
        display: inline-block;
        text-align: justify;
        padding: .5em .5em;
        margin: 1em 0;
        font-size: 1.2em;
        border-top: 1px solid var(--mosi-gray-1);
        border-bottom: 1px solid var(--mosi-gray-1);
    }
</style>
