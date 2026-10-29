<script>
    import TranslationPanel from './translation-panel.svelte'
    import LoginPanel from './login-panel.svelte'
    import LoginPanelGuard from '../guards/login-panel-guard.svelte';
    import RecordingPanel from './recording-panel.svelte'
    import RecordingConfirmationPanel from './recording-confirmation-panel.svelte'
    import {current_panel} from '../../stores/panel.js'
</script>


<section id="mosi-content">
    {#if $current_panel === 'translation'}
        <TranslationPanel/>
    {:else if $current_panel === 'login'}
        <LoginPanel/>
    {:else if $current_panel === 'recording'}
        <LoginPanelGuard>
            <RecordingPanel/>
        </LoginPanelGuard>
    {:else if $current_panel === 'confirm-recording'}
        <LoginPanelGuard>
            <RecordingConfirmationPanel/>
        </LoginPanelGuard>
    {/if}
</section>


<style>
    #mosi-content {
        display: flex;
        overflow: hidden;
        height: calc(100% - 3.2em);
        flex-direction: column;
        margin: 1em;
        padding: .6em;
        border: .1em solid var(--mosi-gray-1);
        border-radius: 2%;
    }
</style>
