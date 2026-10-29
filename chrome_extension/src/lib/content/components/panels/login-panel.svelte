<script>
    import Button from '../interaction/button.svelte'
    import {current_panel} from '../../stores/panel.js'
    import {login} from '../../services/user.js'

    let {redirect = true} = $props()
    let username = $state()
    let password = $state()

    /**
     * @param {SubmitEvent} event
     */
    function on_submit(event) {
        event.preventDefault()
        login({
            username_or_email: username.toLowerCase().trim(),
            password: password.trim()
        }).then(() => {
            if (redirect) {
                current_panel.set('translation')
            }
        })
        password = ''
    }
</script>


<form id="mosi-login-form" onsubmit={on_submit}>

    <div class="mosi-field-group">
        <input name="username" id="mosi-username"
               autocomplete="username" placeholder=" "
               type="text" bind:value={username}/>
        <label for="mosi-username">Nom d'utilisateur</label>
    </div>

    <div class="mosi-field-group">
        <input name="password" id="mosi-password"
               autocomplete="current-password" placeholder=" "
               type="password" bind:value={password}/>
        <label for="mosi-password">Mot de passe</label>
    </div>

    <p>
        Veuillez vous connecter à votre compte. Cela vous permettra d'<span>enregistrer vos propres signes</span> ainsi
        que de rejoindre une communauté dans laquelle les <span>partager</span>.
    </p>

    <div class="mosi-actions">
        <Button>Me connecter</Button>
        <Button>Créer un compte</Button>
    </div>

    <div class="mosi-actions">
        <Button onclick={() => (current_panel.set('translation'))}>Annuler</Button>
    </div>
</form>


<style>
    #mosi-login-form {
        padding: 2em;
        display: flex;
        flex-direction: column;
        align-items: center;
    }

    #mosi-login-form > p {
        text-align: justify;
    }

    #mosi-login-form > p > span {
        color: var(--mosi-blue-1);
        text-shadow: .1em .1em 1em rgba(0, 0, 0, 0.2);
    }

    .mosi-field-group {
        position: relative;
        width: fit-content;
        margin: 1.4em auto;
        isolation: isolate;
        outline: .1em solid var(--mosi-blue-1);
        border-radius: 1em;
    }

    .mosi-field-group:hover, .mosi-field-group:has(input:focus) {
        outline-width: .16em;
    }

    .mosi-field-group > input {
        all: unset;
        display: inline-block;
        margin: .6em 1em;
        font-size: 1.2em;
        border-bottom: 1px solid var(--mosi-gray-1);
    }

    .mosi-field-group > label {
        position: absolute;
        top: -0.8em;
        left: 1.2em;
        display: inline-block;
        padding: 0 .5em;

        background-color: var(--mosi-white);
        font-size: 1.2em;
    }

    .mosi-actions {
        margin-top: 3em;
    }
</style>
