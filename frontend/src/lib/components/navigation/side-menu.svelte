<script>
    import MenuIcon from '../icons/menu-icon.svelte'

    let {children} = $props()
    let opened = $state(false)
</script>


<div id="side-menu" class:opened={opened}>
    <button class="side-menu_button" onclick={() => (opened = !opened)}>
        <MenuIcon/>
    </button>

    <div class="side-menu_content">
        {@render children?.()}
    </div>
</div>

<style>
    #side-menu {
        position: absolute;
        /*position: relative;*/
        top: 0;
        z-index: 10000;
        --menu-width: min(32rem, 100% - 4rem);
        left: calc(-1 * var(--menu-width));
        min-width: var(--menu-width);
        max-width: var(--menu-width);
        min-height: min(100%, 100rem);
        max-height: 100rem;
        padding: 1rem;
        background-color: var(--mosi-background-light);
        border: .15rem solid var(--mosi-background);
        transition: left .2s ease-in-out;
    }

    .side-menu_content {
        overflow: hidden;
    }

    #side-menu.opened {
        left: 0;
    }

    .side-menu_button {
        all: unset;
        display: grid;
        box-sizing: border-box;
        place-items: center;
        position: absolute;
        top: -.15rem;
        right: -4rem;
        width: 4rem;
        height: 4rem;
        background-color: var(--mosi-background-light);

        --rounded-radius: .8rem;
        border: .15rem solid var(--mosi-background);
        border-left: none;
        border-top-right-radius: var(--rounded-radius);
        border-bottom-right-radius: var(--rounded-radius);

        font-size: 2.4rem;
    }

    .side-menu_button:hover {
        background-color: var(--mosi-background);
    }

    .side-menu_button:focus-visible {
        outline: .15rem solid red;
    }

    @media (min-width: 1200px) {
        #side-menu {
            position: relative;
            left: 0;
            border-radius: .8rem;
        }

        .side-menu_button {
            display: none;
        }
    }
</style>
