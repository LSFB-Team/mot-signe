<script>
    import {notifications} from '$lib/stores/notifications.js'
    import {fade} from 'svelte/transition'
    import {flip} from 'svelte/animate'

    const fade_duration = 300
</script>


{#if $notifications.length > 0}
    <div class="notifications">
        {#each $notifications as notification (notification.id)}
            <div class="alert alert-{notification.type}"
                 role="alert"
                 transition:fade={{duration: fade_duration}}
                 animate:flip={{duration: 300}}
            >
                {notification.text}
                <button type="button" class="btn-close fs-6" aria-label="Fermer la notification"></button>
            </div>
        {/each}
    </div>
{/if}


<style>
    .notifications {
        position: fixed;
        top: 5rem;
        right: 2rem;
        display: flex;
        flex-direction: column;
        gap: 1rem;
        z-index: 100;
    }
</style>
