<script>
    let {value = $bindable(), on_updated=() => {}, stalling_duration=2000} = $props()
    let length = $derived(Math.max(value.length, 3))

    function on_change() {
        on_updated(value)
    }

    /**
     * @param {KeyboardEvent} event
     */
    function on_keydown(event) {
        if (event.key === 'Enter') {
            event.preventDefault()
            on_updated(value)
        }
    }

</script>


<input
        class="mosi-editable-text"
        type="text"
        bind:value={value}
        style:max-width="{length}ch"
        onchange={on_change}
        onkeydown={on_keydown}
/>


<style>
    .mosi-editable-text {
        all: unset;
        background: transparent;
        font-size: 1em;
    }
</style>
