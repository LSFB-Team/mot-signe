<script>
    import {selected_word} from '../../stores/word.js'

    import Header from '../text/header.svelte'
    import Translations from '../translation/translations.svelte'
    import EditableText from '../interaction/editable-text.svelte'

    /**
     * @param {string} new_word
     */
    function on_word_changed(new_word) {
        selected_word.set(new_word)
    }
</script>


<Header>
    Traduction <span title="Langue des signes de Belgique Francophone">LSFB</span> du mot :
    <span id="mosi_word"><EditableText value={$selected_word} on_updated={on_word_changed}/></span>
</Header>

<Translations/>
