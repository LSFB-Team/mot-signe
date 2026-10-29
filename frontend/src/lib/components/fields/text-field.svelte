<script>
    /**
     * @typedef {Object} TextFieldProps
     * @property {string} label - Label of the text field.
     * @property {string} name - Name (and id) of the field.
     * @property {string} [type='text'] - Type of the field (text, password, textarea, etc).
     * @property {string | null} [autocomplete=null] - Autocompletion type.
     * @property {string[]} [classes=[]] - Additional classes on the input HTML element.
     * @property {string} [placeholder=''] - Placeholder in the field.
     * @property {boolean} [disabled=false] -If true, the field is disabled.
     * @property {boolean} [required=true] - If true, the field is required.
     * @property {string} [value=''] - Bindable value of the text field.
     * @property {string} [error_message=''] - todo
     * @property {boolean} [invalid=false] - todo
     */

    /** @type {TextFieldProps} */
    let {
        label = "",
        name = "",
        type = "text",
        autocomplete = null,
        classes = [],
        placeholder = "",
        disabled = false,
        required = true,
        value = $bindable(""),
        error_message = "",
        invalid = false,
    } = $props();
</script>

<div class="mb-3" style="max-width: 40rem">
    {#if label.length > 0}
        <label for={name} class="form-label">{label}</label>
    {/if}

    {#if type === "text-area"}
        <textarea
            {name}
            class="form-control {classes.join(' ')}"
            id={name}
            bind:value
            {placeholder}
            {disabled}
            {required}
            class:is-invalid={invalid}>{value}</textarea
        >
    {:else if type === "text"}
        <input
            type="text"
            {name}
            bind:value
            class="form-control {classes.join(' ')}"
            id={name}
            {autocomplete}
            {placeholder}
            {disabled}
            {required}
            class:is-invalid={invalid}
        />
    {:else if type === "email"}
        <input
            type="email"
            {name}
            bind:value
            class="form-control {classes.join(' ')}"
            id={name}
            {placeholder}
            {disabled}
            {required}
            class:is-invalid={invalid}
        />
    {:else if type === "password"}
        <input
            type="password"
            {name}
            bind:value
            class="form-control {classes.join(' ')}"
            id={name}
            autocomplete="current-password"
            {placeholder}
            {disabled}
            {required}
            class:is-invalid={invalid}
        />
    {/if}

    <div class="invalid-feedback">{error_message}</div>
</div>
