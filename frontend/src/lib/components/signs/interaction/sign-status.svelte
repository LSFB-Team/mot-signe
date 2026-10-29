<script>
    let { current_selection = $bindable("validated") } = $props();
    let selection = $state([
        { id: "all", name: "Tous les signes" },
        { id: "approved", name: "Signes validés" },
        { id: "pending", name: "Signes en attente" },
    ]);
</script>

<select
    class="sign-status-selector form-select"
    aria-label="Status du signe"
    bind:value={current_selection}
>
    {#each selection as field}
        <option value={field.id}>{field.name}</option>
    {/each}
</select>

<style>
    .sign-status-selector {
        max-width: 18rem;
    }
</style>
