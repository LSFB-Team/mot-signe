<script>
    import { page } from "$app/state";
    import { LexiconMembership } from "$lib/entities/lexicon.js";

    let { children, data } = $props();

    /** @type {LexiconMembership | undefined} */
    let lexicon_membership = $derived(data.lexicon_membership);
    let child_id = $derived.by(() => {
        const route_parts = page?.route?.id?.split("/");
        return route_parts?.[route_parts.length - 1];
    });
</script>

<div class="lexicon-page">
    {#if lexicon_membership}
        <h1 class="lexicon-page_header">
            {lexicon_membership.lexicon.name}
            {#if lexicon_membership.is_admin}
                <span class="badge rounded-pill bg-success">Admin</span>
            {/if}
            {#if lexicon_membership.lexicon.is_public}
                <span class="badge rounded-pill bg-info">Public</span>
            {/if}
        </h1>
        <p class="lexicon-page_description">
            {lexicon_membership.lexicon.description}
        </p>

        {#if lexicon_membership.lexicon.source_url}
            <p class="lexicon-page_source">
                Source : <a
                    href={lexicon_membership.lexicon.source_url}
                    target="_blank"
                >
                    {lexicon_membership.lexicon.source_url}</a
                >
            </p>
        {/if}

        <ul class="lexicon-page_tabs nav nav-pills">
            <li class="nav-item">
                <a
                    class="nav-link"
                    class:active={child_id === "signs"}
                    href="/lexicons/{lexicon_membership.lexicon.id}/signs"
                >
                    Signes
                    {#if lexicon_membership.nb_pending_entries > 0 && lexicon_membership.is_admin}
                        <span class="badge rounded-pill bg-danger">
                            {lexicon_membership.nb_pending_entries}
                            <span class="visually-hidden"
                                >membres non validés</span
                            >
                        </span>
                    {/if}
                </a>
            </li>
            {#if !lexicon_membership.lexicon.is_public || lexicon_membership.is_admin}
                <li class="nav-item">
                    <a
                        class="nav-link"
                        class:active={child_id === "members"}
                        href="/lexicons/{lexicon_membership.lexicon.id}/members"
                    >
                        Membres
                        {#if lexicon_membership.nb_pending_members > 0}
                            <span class="badge rounded-pill bg-danger">
                                {lexicon_membership.nb_pending_members}
                                <span class="visually-hidden"
                                    >membres non validés</span
                                >
                            </span>
                        {/if}
                    </a>
                </li>

                {#if lexicon_membership.is_admin}
                    <li class="nav-item">
                        <a
                            class="nav-link"
                            class:active={child_id === "settings"}
                            href="/lexicons/{lexicon_membership.lexicon
                                .id}/settings">Paramètres</a
                        >
                    </li>
                {/if}
            {/if}
        </ul>

        <section class="lexicon-page_content">
            {@render children()}
        </section>
    {/if}
</div>

<style>
    .lexicon-page_header {
        text-align: center;
        font-size: 3.2rem;
        letter-spacing: 0.2rem;
        color: var(--mosi-content);
    }

    .lexicon-page_description {
        text-align: center;
    }

    .lexicon-page_source {
        text-align: center;
    }

    .lexicon-page_tabs {
        margin: 1rem 0;
        justify-content: center;
    }

    .lexicon-page_content {
        margin-top: 1rem;
        padding: 1rem;
        border: 1px solid var(--mosi-background-light);
        border-radius: 0.8rem;
    }
</style>
