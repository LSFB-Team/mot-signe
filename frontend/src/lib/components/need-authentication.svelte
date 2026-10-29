<script>
    import { goto } from "$app/navigation"
    import {browser} from '$app/environment'
    import {user as user_store, tried_auto_login} from '$lib/stores/user.js'

    let {children} = $props()
    let is_authorized = $state(false)
    let checked = $state(false)

    $effect(() => {
        if (!$tried_auto_login) {
            return
        }

        if (!browser) {
            is_authorized = true
            checked = false
        }
        const current_user = $user_store
        if (!current_user) {
            console.log("User not logged in. Redirecting...")
            goto("/", {replaceState: true})
            is_authorized = false
        } else {
            is_authorized = true
        }
        checked = true
    })

    $inspect($tried_auto_login)
</script>

{#if is_authorized && (checked || !browser)}
    {@render children()}
{/if}