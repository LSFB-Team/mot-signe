
<div class="mosi-recording-progression">
</div>

<style>
    .mosi-recording-progression {
        position: absolute;
        bottom: 0;
        left: 0;
        display: block;
        width: 0;
        height: .5em;
        background-color: rgba(1, 178, 175, 0.8);
        animation: mosi-recording-bar-progression;
        animation-duration: 5s;
        animation-timing-function: linear;
        animation-fill-mode: forwards;
    }

    @keyframes mosi-recording-bar-progression {
        0% {
            width: 0;
        }
        100% {
            width: 100%;
        }
    }
</style>