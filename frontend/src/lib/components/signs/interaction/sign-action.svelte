<script>
    let {icon='bi-arrows-fullscreen', title='Agrandir le signe en plein écran'} = $props()
</script>

<button type="button" class="btn btn-sm btn-light" aria-label={title} title={title}>
    <i class="bi {icon}"></i>
</button>
