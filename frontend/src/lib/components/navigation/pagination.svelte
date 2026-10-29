<script>
    import { page } from "$app/state"
    import {goto} from '$app/navigation'
    let {current_page, nb_pages, size = 5} = $props()
    let first_page = $derived(Math.max(current_page - Math.floor(size / 2), 1))
    let last_page = $derived(Math.min(first_page + size - 1, nb_pages))
    let page_range = $derived.by(() => {
        const range = []
        for (let page = first_page; page <= last_page; page++) {
            range.push(page)
        }
        return range
    })

    /**
     * @param {number} new_page
     */
    function change_page(new_page) {
        const url_params = page.url.searchParams
        url_params.set('page', new_page.toString())
        url_params.delete('page', '1')
        goto(`?${url_params.toString()}`)
    }
</script>


<nav aria-label="Naviguer entre les pages">
    <ul class="pagination">
        {#if current_page > Math.ceil(size / 2)}
            <li class="page-item">
                <button class="page-link" aria-label="Première page" onclick={() => (change_page(1))}>1</button>
            </li>
        {/if}
        {#if current_page > 1}
            <li class="page-item">
                <button class="page-link" aria-label="Page précédente" onclick={() => (change_page(current_page - 1))}>&lsaquo;</button>
            </li>
        {/if}
        {#each page_range as page}
            <li class="page-item" class:active={page === current_page}>
                <button class="page-link" aria-label="Page {page}" onclick={() => (change_page(page))}>{page}</button>
            </li>
        {/each}
        {#if current_page < nb_pages}
            <li class="page-item">
                <button class="page-link" aria-label="Page suivante" onclick={() => (change_page(current_page + 1))}>&rsaquo;</button>
            </li>
        {/if}
        {#if current_page < nb_pages - Math.ceil(size / 2) && nb_pages > 1}
            <li class="page-item">
                <button class="page-link" aria-label="Dernière page" onclick={() => (change_page(nb_pages))}>{nb_pages}</button>
            </li>
        {/if}
    </ul>
</nav>


<style>
    nav {
        margin-top: 2rem;
    }

    .pagination {
        justify-content: center;
    }

    .page-link {
        font-size: 1.2rem;
        padding: .4rem 1rem;
    }
</style>