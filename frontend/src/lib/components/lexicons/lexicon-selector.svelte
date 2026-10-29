<script>
    import {onMount} from 'svelte'

    let loading = $state(false)

    let lexicons = $state([
        {id: '1', name: 'Lexique 1'},
        {id: '2', name: 'Lexique 2'},
        {id: '3', name: 'Lexique 3'},
        {id: '4', name: 'Lexique 4'},
    ])

    /**
     * @param {MouseEvent | KeyboardEvent} event
     */
    function on_menu_clicked(event) {
        event.stopPropagation()
    }

    onMount(() => {

    })

</script>

<div class="lexicons-list dropdown">
    <button class="btn btn-secondary dropdown-toggle" type="button"
            data-bs-toggle="dropdown" aria-expanded="false" disabled={loading}>
        Sélection des lexiques
    </button>
    <div class="dropdown-menu" tabindex="-1" role="button"
         onclick={on_menu_clicked} onkeydown={on_menu_clicked}>
        <h6 class="dropdown-header">Lexiques publiques</h6>
        {#each lexicons as lexicon}
            <div class="dropdown-item">
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" id={lexicon.id}>
                    <label class="form-check-label" for={lexicon.id}>{lexicon.name}</label>
                </div>
            </div>
        {/each}
        <hr class="dropdown-divider">
        <h6 class="dropdown-header">Lexiques privés</h6>
        {#each lexicons as lexicon}
            <div class="dropdown-item">
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" id={lexicon.id}>
                    <label class="form-check-label" for={lexicon.id}>{lexicon.name}</label>
                </div>
            </div>
        {/each}
    </div>
</div>


<style>
    .dropdown-item {
        user-select: none;
    }
</style>

