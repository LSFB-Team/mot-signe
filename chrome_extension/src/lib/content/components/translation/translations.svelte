<script>
    import Translation from './translation.svelte'
    import TranslationActions from './translation-actions.svelte'
    import NavButton from '../interaction/nav-button.svelte'

    import {get_translations} from '../../services/translations.js'
    import {selected_word} from '../../stores/word.js'

    let translations = $state(null)
    let index = $state(0)
    let origin = $state('left')
    let loading = $state(true)

    $effect(() => {
        async function fetch_data() {
            loading = true
            translations = await get_translations($selected_word)
            loading = false
        }

        fetch_data()
    })

    function update_translation(next_or_previous) {
        if (loading) return

        if (next_or_previous === 'next' && index < translations.length - 1) {
            origin = 'right'
            index += 1
        } else if (index > 0) {
            origin = 'left'
            index -= 1
        }
    }

</script>


<div id="mosi-translations">

    {#if loading}
        <p>Chargement en cours...</p>
        <!-- TODO : Implémenter un placeholder -->
    {:else if translations.length === 0}
        <p>Signe non trouvé...</p>
        <!-- TODO : Implémenter un placeholder -->
    {:else}
        {#key index}
            <Translation entry={translations[index]} {origin}/>
        {/key}

        {#if index > 0}
            <div id="nav-previous">
                <NavButton direction="left" onclick={() => update_translation('previous')}/>
            </div>
        {/if}
        {#if index < translations.length - 1}
            <div id="nav-next">
                <NavButton direction="right" onclick={() => update_translation('next')}/>
            </div>
        {/if}
    {/if}
</div>

<TranslationActions/>

<style>
    #mosi-translations {
        position: relative;
        width: 100%;
        height: 100%;
    }

    #nav-previous {
        position: absolute;
        top: 10%;
        left: -.5em;
    }

    #nav-next {
        position: absolute;
        top: 10%;
        right: -.5em;
    }
</style>