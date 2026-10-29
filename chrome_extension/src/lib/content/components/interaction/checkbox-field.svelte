<script>
    let {checked = $bindable(false), label} = $props();
</script>


<div class="mosi-checkbox-container">
    <div class="mosi-checkbox">
        <input type="checkbox" bind:checked={checked}>
        <span class="mosi-checkbox-indicator">&#10004;</span>
    </div>
    <span class="mosi-checkbox-label">{label}</span>
</div>


<style>
    .mosi-checkbox-container {
        display: flex;
        padding: .2em .5em;
        gap: 1em;
    }

    .mosi-checkbox {
        display: block;
        position: relative;
        width: 1.6em;
        height: 1.6em;
        background: var(--mosi-gray-2);
        border-radius: .3em;
    }

    .mosi-checkbox:hover {
        background: var(--mosi-gray-3);
    }

    .mosi-checkbox:has(input:checked) {
        background-color: var(--mosi-blue-1);
    }

    .mosi-checkbox-indicator {
        display: none;
        position: absolute;
        inset: 0;
        line-height: 1.2em;
        text-align: center;
        font-size: 1.2em;
        color: white;
        pointer-events: none;
    }

    input:checked + .mosi-checkbox-indicator {
        display: block;
    }

    .mosi-checkbox > input {
        all: unset;
        position: absolute;
        inset: 0;
    }

    .mosi-checkbox > input:focus-visible {
        outline: .1em solid red;
    }
</style>
