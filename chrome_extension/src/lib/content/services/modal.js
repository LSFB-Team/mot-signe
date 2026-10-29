import App from '../components/app.svelte'
import { mount, unmount } from 'svelte'
import {current_panel} from '../stores/panel.js'

let app = null

export function create_application_in_content() {
    const application_container = document.createElement('div')
    application_container.id = 'mosi-app_container'
    application_container.style.position = 'fixed'
    application_container.style.inset = '0'
    application_container.style.display = 'grid'
    application_container.style.placeItems = 'center'
    application_container.style.zIndex = '100000'
    application_container.style.isolation = 'isolate'
    application_container.addEventListener('mousedown', function (event) {
        if (event.target === application_container) {
            close_application()
        }
    })
    app = mount(App, {target: application_container })
    console.log("[MOSI] Application opened.")
    document.body.appendChild(application_container)
}

export function close_application() {
    if (app) {
        unmount(app, { outro: true }).then(() => {
            const app_container = document.getElementById('mosi-app_container')
            if (app_container) {
                app_container.remove()
            }
            app = null
            current_panel.set('translation')
            console.log('[MOSI] Application closed.')
        })
    }
}
