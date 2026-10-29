<script>
import Button from '../interaction/button.svelte'
import {logout} from '../../services/user.js'
import {current_panel} from '../../stores/panel.js'
import {current_user} from '../../stores/user.js'
import {FRONTEND_URL} from '../../services/urls.js'

function on_new_translation() {
    console.log('Propose new translation.')
    current_panel.set('recording')
}

</script>

<div id="mosi-actions">
    <div class="mosi-left">
        <Button onclick={on_new_translation}>
            Proposer une traduction alternative
        </Button>
        <a href="{FRONTEND_URL}/issues" target="_blank">
            <Button>Signaler un problème</Button>
        </a>
    </div>
    <div class="mosi-right">
        {#if $current_user}
            <Button onclick={() => (logout().then())}>Déconnexion</Button>
            <span>{$current_user.username}</span>
        {:else}
            <Button onclick={() => (current_panel.set('login'))}>Me connecter</Button>
        {/if}
    </div>
</div>

<style>
    #mosi-actions {
        display: flex;
        justify-content: space-between;
    }

    #mosi-actions > div {
        display: flex;
        flex-direction: column-reverse;
        gap: .5em;
    }

    #mosi-actions > .mosi-left {
        max-width: 50%;
    }
    #mosi-actions > .mosi-right {
        max-width: 30%;
    }
</style>