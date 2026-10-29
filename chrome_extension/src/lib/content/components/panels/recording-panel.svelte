<script>
    import Button from '../interaction/button.svelte'
    import WebcamRecording from '../recording/webcam-recording.svelte'
    import RecordingButton from '../recording/recording-button.svelte'
    import Header from '../text/header.svelte'

    import {Recorder} from '../../services/recording.js'
    import {selected_word} from '../../stores/word.js'
    import {recording} from '../../stores/recording.js'
    import {current_panel} from '../../stores/panel.js'
    import {onDestroy} from 'svelte'

    /** @type {string} */
    let phase = $state('start')
    /** @type {number | null} */
    let timer = $state(null)
    /** @type {MediaStream | null} */
    let stream = $state(null)

    function on_click() {
        if (!stream) {
            // TODO: error message here
            return
        }

        const recorder = new Recorder({stream, max_duration: 10})
        phase = 'waiting'
        timer = setTimeout(() => {
            phase = 'recording'
            start_recording(recorder)
        }, 3000)
    }

    /**
     * @param {Recorder} recorder
     */
    function start_recording(recorder) {
        recorder.startRecording()
        recorder.addEventListener('recorded', (event) => {
            console.log('Recorded sign.')
            recording.set(event['detail'].blob)
            current_panel.set('confirm-recording')
        })
        timer = setTimeout(
            () => {
                stop_recording(recorder)
            },
            5000
        )
    }

    /**
     * @param {Recorder} recorder
     */
    function stop_recording(recorder) {
        if (recorder) {
            recorder.stopRecording()
        }
        timer = null
        phase = 'start'
    }

    onDestroy(() => {
        if (timer) {
            clearTimeout(timer)
        }
    })
</script>


<Header>
    Enregistrement d'un signe en <span title="Langue des signes de Belgique Francophone">LSFB</span> pour le mot :
    <span id="mosi_word">{$selected_word}</span>
</Header>

<WebcamRecording {phase} bind:stream={stream}/>

<RecordingButton {phase} onclick={on_click}/>


<div id="mosi-actions">
    <Button onclick={() => (current_panel.set('translation'))}>Annuler</Button>
</div>


<style>
    #mosi-actions {
        display: flex;
        flex-direction: row-reverse;
    }
</style>