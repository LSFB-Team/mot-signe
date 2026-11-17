<!--
@component
Notifications (toasts) of the `notifications` store, stacked in the top-right corner.
Rendered once, in the root layout.

```svelte
<Notification />
```
-->

<script>
    import { notifications } from '$lib/stores/notifications.js'
    import { fade } from 'svelte/transition'
    import { flip } from 'svelte/animate'

    /** Duration of the appearance / disappearance and reordering animations, in milliseconds. */
    const ANIMATION_DURATION = 300
</script>

<div class="notifications" aria-live="polite">
    {#each $notifications as notification (notification.id)}
        <div class="alert alert-{notification.type}"
             role={notification.type === 'danger' ? 'alert' : 'status'}
             transition:fade={{duration: ANIMATION_DURATION}}
             animate:flip={{duration: ANIMATION_DURATION}}
        >
            {notification.text}
            <button type="button"
                    class="btn-close fs-6"
                    aria-label="Fermer la notification"
                    onclick={() => notifications.remove(notification.id)}
            ></button>
        </div>
    {/each}
</div>

<style>
    .notifications {
        position: fixed;
        top: 5rem;
        right: 2rem;
        display: flex;
        flex-direction: column;
        gap: 1rem;
        max-width: min(50rem, calc(100vw - 4rem));
        z-index: 1100;
    }

    .alert {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin: 0;
    }
</style>
