<script>
    import 'sign-language-widgets/global.css'
    import '../app.css'
    import Navbar from '$lib/components/navigation/navbar.svelte'
    import ErrorModal from '$lib/components/error-modal.svelte'
    import Notification from '$lib/components/notification.svelte'
    import {onMount} from 'svelte'
    import {try_auto_login} from '$lib/services/login.service.js'
    import { PUBLIC_FRONT_HOST } from '$env/static/public'

    let {children} = $props()

    onMount(() => {
        try_auto_login().then()
    })

    const FRONT_URL = PUBLIC_FRONT_HOST
</script>

<Navbar/>

<ErrorModal/>

<Notification/>

<main>
    <div class="container mt-4">
        {@render children()}
    </div>
</main>

<style>
    main {
        position: relative;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
    }

    div {
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        min-height: 100%;
    }
</style>
