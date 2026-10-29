<script>
    import {createEventDispatcher, onDestroy, onMount} from "svelte";
    import Login from './modal_old/login.svelte'
    import * as user_store from '../../../stores/user.js'

    let is_authenticated = false
    let user_unsubscribe = null

    const dispatch = createEventDispatcher()

    onMount(() => {
        user_unsubscribe = user_store.user.subscribe(user => {
            is_authenticated = !!user
        })
    })

    onDestroy(() => {
        if (user_unsubscribe) {
            user_unsubscribe()
        }
    })
</script>

{#if is_authenticated}
    <slot>
    </slot>
{:else}
    <Login on:cancel={() => dispatch('cancel')}/>
{/if}