<script>
    /** @type {string} */
    export let label = ''
    /** @type {string} */
    export let name = ''
    /** @type {string | null} */
    export let placeholder = null
    /** @type {{name: string, value: string}[]} */
    export let options = []
</script>

<div class="mb-3">
    <label for={name} class="form-label">{label}</label>
    <select class="form-select" name={name } id={name}>
        {#if placeholder}
            <option value="none" selected>{placeholder}</option>
        {/if}
        {#each options as option}
            <option value={option.value}>{option.name}</option>
        {/each}
    </select>
</div>

<style>
    div {
        max-width: 30rem;
    }
</style>
