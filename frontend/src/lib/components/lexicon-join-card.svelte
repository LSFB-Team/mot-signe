<script>
    import AddBoxIcon from "./icons/add-box-icon.svelte";
</script>

<a class="lexicon-join-card" href="/lexicons/join">
    <span class="lexicon-join-card_text">Rejoindre un lexique</span>
    <span class="lexicon-join-card_icon">
        <AddBoxIcon/>
    </span>
</a>

<style>
    .lexicon-join-card {
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;

        width: 100%;
        min-width: 24rem;
        max-width: 32rem;
        min-height: 18rem;
        max-height: 24rem;

        background: white;
        border-radius: .8rem;
        border: .15rem solid var(--mosi-background);

        text-decoration: none;
        font-size: 2.4rem;
        color: var(--color-gray-1);
    }

    .lexicon-join-card:hover, .lexicon-join-card:focus {
        color: var(--mosi-content);
    }

    .lexicon-join-card_text {
        font-size: 1em;
    }

    .lexicon-join-card_icon {
        font-size: 1.6em;
    }
</style>
