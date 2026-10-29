<script>
    import {user} from '$lib/stores/user.js'
    import {goto} from '$app/navigation'

    /** @type {String}**/
    let search_query = $state('')
    /** @type {HTMLFormElement | undefined} */
    let search_form = $state()

    /**
     * @param {SubmitEvent} event
     */
    function on_submit(event) {
        event.preventDefault()
        if (search_query) {
            goto(`/lexicons?search=${search_query}`)
        }
        if (search_form) {
            search_form.reset()
        }
    }
</script>

<nav class="navbar navbar-expand-lg bg-body-tertiary">
    <div class="container-fluid">
        {#if $user}
            <a class="navbar-brand mosi-icon" href="/dashboard">
                <img src="/icons/mosi_icon.svg" alt="MOSI">
            </a>
        {:else}
            <a class="navbar-brand mosi-icon" href="/">
                <img src="/icons/mosi_icon.svg" alt="MOSI">
            </a>
        {/if}
        <button
                aria-controls="navbar-content"
                aria-expanded="false"
                aria-label="Toggle navigation"
                class="navbar-toggler"
                data-bs-target="#navbar-content"
                data-bs-toggle="collapse"
                type="button"
        >
            <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbar-content">
            <ul class="navbar-nav me-auto mb-2 mb-lg-0">
                <li class="nav-item">
                    {#if $user}
                        <a
                                class="nav-link"
                                aria-current="page"
                                href="/dashboard">Accueil</a
                        >
                    {:else}
                        <a class="nav-link" aria-current="page" href="/"
                        >Accueil</a
                        >
                    {/if}
                </li>
                <li class="nav-item">
                    <a aria-current="page" class="nav-link" href="/lexicons"
                    >Rechercher</a
                    >
                </li>
                {#if $user}
                    <li class="nav-item">
                        <a
                                class="nav-link"
                                aria-current="page"
                                href="/lexicons/me">Mes lexiques</a
                        >
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" aria-current="page" href="/signs/me"
                        >Mes signes</a
                        >
                    </li>
                {/if}

                <li class="nav-item">
                    <a class="nav-link" href="/about">À propos</a>
                </li>
                <li class="nav-item">
                    <a class="nav-link" href="/issues">Signaler un problème</a>
                </li>
            </ul>
            <form
                    class="d-flex my-2 mx-auto"
                    onsubmit={on_submit}
                    role="search"
                    bind:this={search_form}
            >
                <input
                        aria-label="Rechercher un mot"
                        bind:value={search_query}
                        class="form-control me-2"
                        name="search"
                        placeholder="Rechercher un mot..."
                        type="search"
                />
                <button class="btn btn-outline-success" type="submit"
                >Rechercher
                </button
                >
            </form>

            {#if $user}
                <a class="btn btn-outline-primary me-2" href="/users/me">
                    Profile
                </a>
                <a class="btn btn-outline-primary me-2" href="/users/logout">
                    Déconnexion
                </a>
            {:else}
                <a class="btn btn-outline-primary me-2" href="/users/sign-in">
                    Connexion
                </a>
                <a class="btn btn-outline-primary me-2" href="/users/sign-up">
                    Créer un compte
                </a>
            {/if}
        </div>
    </div>
</nav>


<style>
    .mosi-icon {
        width: 6rem;
        height: 6rem;
    }

    .mosi-icon img {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: contain;
    }
</style>

