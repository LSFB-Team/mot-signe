<!--
@component
Renders its content only for a signed-in user. While the automatic sign in is running, a spinner is shown;
visitors are redirected to the home page.

```svelte
<NeedAuthentication>
    <SignCreation />
</NeedAuthentication>
```
-->

<script>
    import { goto } from "$app/navigation"
    import { user as user_store, tried_auto_login } from '$lib/stores/user.js'

    /**
     * @typedef {Object} Props
     * @property {import('svelte').Snippet} children - Content reserved to signed-in users.
     */

    /** @type {Props} */
    let { children } = $props()

    $effect(() => {
        if ($tried_auto_login && !$user_store) {
            goto("/", { replaceState: true })
        }
    })
</script>

{#if $user_store}
    {@render children()}
{:else if !$tried_auto_login}
    <div class="text-center text-secondary mt-5" role="status">
        <span class="spinner-border spinner-border-sm" aria-hidden="true"></span>
        Connexion en cours...
    </div>
{/if}
