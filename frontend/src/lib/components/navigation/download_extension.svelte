<script>
    import FirefoxIcon from '../icons/firefox-icon.svelte'
    import ChromeIcon from '../icons/chrome-icon.svelte'

    const chrome_extension_url = 'https://chromewebstore.google.com/detail/mot-signe-lsfb/nmoebhgeagpimcmnloenckfkhphfaadg?authuser=0&hl=fr'
    const firefox_extension_url = 'https://addons.mozilla.org/en-US/firefox/addon/mot-signe-lsfb/'
</script>

<div class="row">
    <h1 class="text-center">Téléchargez l'extension !</h1>

    <div class="download-buttons_container">
        <a href={firefox_extension_url}
           target="_blank"
           title="Télécharger l'extension Firefox"
        >
            <button class="download-button">
                <FirefoxIcon/>
            </button>
        </a>

        <a href={chrome_extension_url}
           target="_blank"
           title="Télécharger l'extension Chrome"
        >
            <button class="download-button">
                <ChromeIcon/>
            </button>
        </a>
    </div>
</div>


<style>
    .download-buttons_container {
        display: flex;
        justify-content: center;
        flex-wrap: wrap;
        max-width: 50rem;
        gap: 2rem;
        margin: 3.2rem auto 0 auto;
    }

    .download-button {
        display: grid;
        place-items: center;
        min-width: 100%;
        height: 6rem;
        border-radius: .5rem;
        font-size: 4rem;
        background: #1368e8;
        color: white;
        border: none;
        transition: all .1s;
    }

    .download-button:hover, .download-button:active {
        background: white;
        color: #1368e8;
        border: .3rem solid #1368e8;
    }

    a {
        width: calc(50% - 1rem);
        min-width: 20rem;
    }
</style>
