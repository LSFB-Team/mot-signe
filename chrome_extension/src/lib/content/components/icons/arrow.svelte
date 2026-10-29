<script>
    export let direction = 'right'
</script>


<div class="mosi-icon" class:mosi-flipped={direction === 'left'}>
    <svg fill="currentColor" height="100%" viewBox="0 0 16 16" width="100%" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 8a.5.5 0 0 1 .5-.5h5.793L8.146 5.354a.5.5 0 1 1 .708-.708l3 3a.5.5 0 0 1 0 .708l-3 3a.5.5 0 0 1-.708-.708L10.293 8.5H4.5A.5.5 0 0 1 4 8z"
              fill-rule="evenodd"/>
    </svg>
</div>


<style>
    .mosi-icon {
        width: 100%;
        height: 100%;
    }

    .mosi-icon.mosi-flipped > svg {
        transform: scaleX(-1);
    }
</style>