<script>
    import CheckboxField from './checkbox-field.svelte'

    let {options = $bindable(), label = 'Sélectionnez des options'} = $props()
    let active = $state(false)
</script>


<div class="mosi-multiselect" class:active>
    <button class="mosi-multiselect-text" onclick={() => active = !active}>{label}</button>
    <div class="mosi-multiselect-options">
        {#each options as option}
            <div class="mosi-multiselect-option">
                <CheckboxField label={option.label} bind:checked={option.checked}/>
            </div>
        {/each}
    </div>
</div>


<style>
    .mosi-multiselect {
        display: block;
        position: relative;
        width: fit-content;
        z-index: 1000;
    }

    .mosi-multiselect > .mosi-multiselect-text {
        all: unset;
        display: inline-block;
        padding: .2em 1em;
        border: .1em solid var(--mosi-blue-1);
        border-radius: .5em;
        user-select: none;
        cursor: pointer;
    }

    .mosi-multiselect.active > .mosi-multiselect-text {
        border-bottom-left-radius: 0;
        border-bottom-right-radius: 0;
    }

    .mosi-multiselect-options {
        max-height: 0;
        opacity: 0;
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        overflow-y: hidden;
        transition: max-height .2s ease-in-out, opacity .2s ease-in;
        background-color: var(--mosi-white);
        border: .1em solid var(--mosi-blue-1);
        border-bottom-left-radius: .5em;
        border-bottom-right-radius: .5em;
    }

    .mosi-multiselect.active > .mosi-multiselect-options {
        max-height: 10em;
        opacity: 1;
    }

    .mosi-multiselect-option {
        display: block;
    }

    .mosi-multiselect-option:not(:last-child) {
        border-bottom: 1px solid var(--mosi-blue-1);
    }

    .mosi-multiselect-option:hover {
        background-color: var(--mosi-blue-1);
    }
</style>