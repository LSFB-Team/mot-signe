<script>
  import {sign_in_modal} from '$lib/stores/modal.js'
  import {onMount} from 'svelte'

  /** @type {HTMLVideoElement} */
  let video
  let is_loading = true

  onMount(() => {
    if (video?.readyState >= 3) {
      is_loading = false
    }
  })

  function close_modal() {
    sign_in_modal.set(null)
  }
</script>


{#if $sign_in_modal}
    <h2>{$sign_in_modal.url}</h2>
    <!-- TODO : improve a11y handle in upcoming Svelte5 -->
    <dialog open on:click|self={close_modal} role="presentation">
        <div class="video-container-zoomed">
            <video src={$sign_in_modal.url}
                   autoplay loop muted playsinline preload="metadata"
                   controls
                   on:loadeddata={() => (is_loading = false)}
                   on:waiting={() => (is_loading = true)}
                   on:canplay={() => (is_loading = false)}
            />

            {#if is_loading}
                <div class="overlay">
                    <div class="spinner-border text-light" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                </div>
            {/if}

            <button type="button" class="close-btn btn btn-light text-danger text-bold fs-4" on:click={close_modal}>
                <i class="bi bi-x-lg"></i>
            </button>
        </div>
    </dialog>
{/if}


<style>
    dialog {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: 10000;
        border: none !important;
        background-color: rgba(0, 0, 0, 0.4) !important;
    }

    /* Fix for Firefox */
    /*noinspection CssInvalidPseudoSelector*/
    dialog:modal {
        max-width: 100dvw;
        max-height: 100dvh;
    }

    .video-container-zoomed {
        position: relative;
        max-width: max(30rem, 70dvw);
        max-height: 90dvh;
        aspect-ratio: 16 / 9;
        background: black;
        margin: 1rem auto;
        border-radius: 1rem;
        overflow: hidden;
        box-shadow: rgba(0, 0, 0, 0.25) 0 5rem 5rem,
        rgba(0, 0, 0, 0.12) 0 -1.2rem 3rem,
        rgba(0, 0, 0, 0.12) 0 .4rem .6rem,
        rgba(0, 0, 0, 0.17) 0 1.2rem 1.3rem,
        rgba(0, 0, 0, 0.09) 0 -.3rem .5rem;
    }

    .overlay {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        display: grid;
        place-items: center;
    }

    .close-btn {
        position: absolute;
        top: 2rem;
        right: 2rem;
    }

    video {
        width: 100%;
        height: 100%;
        object-fit: contain;
        object-position: center;
    }
</style>
