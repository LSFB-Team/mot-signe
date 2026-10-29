<script>
    import LoginPanel from '../panels/login-panel.svelte'
    import {current_user} from '../../stores/user.js'

    let { children } = $props()
</script>

{#if $current_user}
    {@render children()}
{:else}
    <LoginPanel redirect={false} />
{/if}



