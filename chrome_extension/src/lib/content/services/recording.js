
/**
 * Recorder that is able to start and stop a video stream recording.
 * When the recorder stops recording, the recorded video is stored as a `Blob` into the `recording` store.
 *
 * @class
 * @param {Object} options
 * @param {MediaStream} option.stream - Input video stream that is recorded.
 * @param {number} option.max_duration - Maximum duration (in seconds) of the recording before automatically
 * stopping the recording.
 * @param {number} option.bit_rate - Targeted bitrate for the resulting recording.
 */
export class Recorder extends EventTarget {

    recorded_chunks = []
    timeout_registration = null

    constructor({stream, max_duration = 5, bit_rate = 1500000}) {
        super()
        this.max_duration = max_duration
        this.recorder = new MediaRecorder(stream, {bitsPerSecond: bit_rate, mimeType: 'video/webm'})
        this.recorder.addEventListener('dataavailable', (event) => {
            if (event.data.size > 0) {
                this.recorded_chunks.push(event.data)
            }
        })
        this.recorder.addEventListener('stop', () => {
            const recording = new Blob(this.recorded_chunks, {
                type: 'video/webm'
            })
            this.recorded_chunks = []
            // recording_store.set(recording)
            const event = new CustomEvent('recorded', {detail: {blob: recording}})
            this.dispatchEvent(event)
        })
    }

    /**
     * Start recording the input video stream.
     */
    startRecording() {
        this.recorder.start()
        this.timeout_registration = setTimeout(() => {
            this.recorder.stop()
        }, this.max_duration * 1000)
    }

    /**
     * Stop recording the input video stream and send the Blob to the `recording` store.
     * This function is automatically called at the end of the timeout.
     * The timeout is canceled if you call it manually.
     */
    stopRecording() {
        if (this.timeout_registration) {
            clearTimeout(this.timeout_registration)
        }
        this.recorder.stop()
    }
}