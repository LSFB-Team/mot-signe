<script>
    import MultiselectField from '../interaction/multiselect-field.svelte'
    import {onMount} from 'svelte'
    import {get_user_lexicons} from '../../services/lexicons.js'

    let lexicon_options = $state([])

    onMount(() => {
        get_user_lexicons()
            .then((fetched_lexicons) => {
                lexicon_options = fetched_lexicons
                    .filter(lex_mem => (lex_mem.is_admin || !lex_mem.lexicon.is_public))
                    .map(lex_mem => ({
                        value: lex_mem.lexicon.id,
                        label: lex_mem.lexicon.name,
                        checked: !lex_mem.lexicon.is_public,
                    }))
            })
            .catch()
    })

    /**
     * @return {string[]}
     */
    export function get_selected_lexicon_ids() {
        return lexicon_options.filter(lex => lex.checked).map(lex => lex.value)
    }

</script>

<MultiselectField bind:options={lexicon_options} label="Ajouter aux lexiques..."/>
