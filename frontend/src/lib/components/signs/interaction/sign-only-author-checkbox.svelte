<script>
    let {only_author_signs = $bindable(false)} = $props()
</script>

<div class="form-check form-switch">
    <input class="form-check-input" type="checkbox" role="switch" id="only-author-signs-switch" bind:checked={only_author_signs}>
    <label class="form-check-label" for="only-author-signs-switch">Seulement mes signes</label>
</div>
