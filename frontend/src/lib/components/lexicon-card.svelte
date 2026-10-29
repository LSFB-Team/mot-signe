<script>
    import PersonIcon from "./icons/person-icon.svelte";
    import HandsIcon from "./icons/hands-icon.svelte";

    /**
     * @type {{lexicon_membership: import('$lib/entities/lexicon.js').LexiconMembership}}
     */
    let { lexicon_membership } = $props();
    /**
     * @type {import('$lib/entities/lexicon.js').Lexicon}
     */
    let lexicon = $derived(lexicon_membership.lexicon);
</script>

<a class="lexicon-card" href="/lexicons/{lexicon.id}">
    <div class="lexicon-card_header">
        <h3>{lexicon.name}</h3>
        {#if lexicon_membership.is_admin}
            <span class="badge rounded-pill bg-success">Admin</span>
        {/if}
    </div>
    <div class="lexicon-card_footer">
        {#if !lexicon.is_public}
            <span class="lexicon-card_info">
                {lexicon_membership.nb_members}
                <PersonIcon />
                {#if lexicon_membership.nb_pending_members > 0 && lexicon_membership.is_admin}
                    <span class="badge rounded-pill bg-danger">
                        {lexicon_membership.nb_pending_members}
                        <span class="visually-hidden">membres non validés</span>
                    </span>
                {/if}
            </span>
        {:else}
            <span>Public</span>
        {/if}
        <span class="lexicon-card_info">
            {lexicon_membership.nb_entries}
            <HandsIcon />
            {#if lexicon_membership.nb_pending_entries > 0 && lexicon_membership.is_admin}
                <span class="badge rounded-pill bg-danger">
                    {lexicon_membership.nb_pending_entries}
                    <span class="visually-hidden">signes non validés</span>
                </span>
            {/if}
        </span>
    </div>
</a>

<style>
    .lexicon-card {
        display: flex;
        flex-direction: column;

        width: 100%;
        min-width: 24rem;
        max-width: 32rem;
        min-height: 18rem;
        max-height: 24rem;

        background: var(--mosi-background-light);
        border-radius: 0.8rem;
        border: 0.15rem solid var(--mosi-background);

        text-decoration: none;
        color: black;
    }

    .lexicon-card:hover,
    .lexicon-card:focus {
        /*background: var(--mosi-background);*/
        color: var(--mosi-content);
    }

    .lexicon-card_info {
        position: relative;
        display: inline-block;
        font-size: 1.8rem;
    }

    .lexicon-card_info > span {
        position: absolute;
        top: 0;
        right: 0;
        transform: translate(80%, -50%);
        font-size: 1.2rem;
    }

    .lexicon-card_header {
        display: grid;
        place-items: center;
        text-align: center;
        height: 75%;
    }

    .lexicon-card_header > h3 {
        font-size: 2.6rem;
        letter-spacing: 0.4rem;
        text-shadow: 0 0 2.4rem rgba(0, 0, 0, 0.8);
    }

    .lexicon-card_footer {
        flex-grow: 1;
        display: flex;
        padding: 0.2rem 1rem;
        justify-content: space-evenly;
        align-items: center;
        gap: 1rem;
    }
</style>
