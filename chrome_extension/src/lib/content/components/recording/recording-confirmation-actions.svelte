<script>
    import Button from '../interaction/button.svelte'
    import {current_panel} from '../../stores/panel.js'

    let {on_confirm} = $props()
</script>


<div id="mosi-actions">
    <Button onclick={() => (current_panel.set('translation'))}>
        Annuler
    </Button>
    <Button onclick={() => (current_panel.set('recording'))}>
        Recommencer
    </Button>
    <Button onclick={on_confirm}>
        Confirmer
    </Button>
</div>


<style>
    #mosi-actions {
        display: flex;
        justify-content: space-between;
        gap: .5em;
    }
</style>