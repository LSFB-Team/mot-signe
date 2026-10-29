<script>

    import {onDestroy} from 'svelte'

    /**
     * @type {{
     *     video?: HTMLVideoElement,
     *     stream?: MediaStream,
     * }}
     */
    let {video = $bindable(null), stream = $bindable(null)} = $props()

    /**
     * @return {Promise<MediaStream>}
     */
    async function load_webcam_stream() {
        const media_devices = navigator.mediaDevices
        return await media_devices.getUserMedia({
            video: {
                facingMode: 'user',
            },
            audio: false,
        })
    }

    $effect(() => {
        if (!video) {
            console.error('Could not load the webcam video element.')
            return
            // TODO : display error message here
        }

        load_webcam_stream()
            .then(webcam_stream => {
                stream = webcam_stream
                video.srcObject = stream
                video.addEventListener('loadedmetadata', () => {
                    video.play()
                })
            })
            .catch(err => {
                console.error(err)
                // TODO : display error message here
            })
    })

    onDestroy(() => {
        if (stream) {
            stream.getTracks().forEach(track => track.stop())
        }
    })
</script>


<video autoplay muted bind:this={video} id="mosi-video"></video>


<style>
    #mosi-video {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: contain;
        object-position: center;
        transition: box-shadow .2s;
    }
</style>