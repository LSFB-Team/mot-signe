<script>
    import { onMount, onDestroy, createEventDispatcher } from "svelte";

    export let seconds = 10
    let interval
    let timer
    const dispatch = createEventDispatcher()

    onMount(() => {
        timer.style.animationDuration = `${seconds}s`
        timer.style.animationPlayState = 'running'
        interval = setInterval(() => {
            if (seconds > 0) {
                seconds--
            }
            else {
                clearInterval(interval)
                dispatch('over')
            }
        }, 1000)
    })

    onDestroy(() => {
        clearInterval(interval);
    })
</script>

<div>
    <svg class="mosi-timer" viewBox="0 0 40 40" bind:this={timer}>
        <circle r="16" cx="20" cy="20"></circle>
    </svg>
    {seconds}
</div>

<style>
    div {
        position: relative;
        display: grid;
        place-items: center;
        width: 100%;
        height: 100%;
    }

    .mosi-timer {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        object-fit: contain;
        stroke-dasharray: 113;
        stroke-dashoffset: 0;
        stroke-linecap: round;
        stroke-width: calc(.5 * var(--mosi-font-size));
        stroke: currentColor;
        fill: none;
        animation: linear 0s normal forwards paused mosi-timer-countdown;
        transform: rotateY(-180deg) rotateZ(-90deg);
    }

    @keyframes mosi-timer-countdown {
        0% {
            stroke-dashoffset: 0;
        }
        100% {
            stroke-dashoffset: 113px;
        }
    }
</style>