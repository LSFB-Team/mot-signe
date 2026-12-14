# mot-signe (MOSI)

Collaborative sign language lexicon ("Give Me a Sign V2"): users record or import videos of signs, tag them with French words and share them in lexicons.

## Layout

- `frontend/` — SvelteKit 3 single-page app (Svelte 5, static adapter, Bootstrap 5 from CDN). Package manager: pnpm.
- `backend/` — FastAPI REST API (Python 3.13), with PostgreSQL, Meilisearch and the media service (see `compose.yml`, `doc/backend.md`).
- `media/` — stateless ffmpeg conversion micro-service (FastAPI), only called by the backend (`media/README.md`).
- `chrome_extension/` — browser extension (Svelte + Vite), independent of the frontend.

## Backend

- Run the stack: `docker compose -f compose.yml -f compose.dev.yml --profile backend up --build` (needs the root `.env` and `deploy_config/secrets/*.txt`). Dev extras: Mailpit at http://localhost:8025 catches every email, media service docs at http://localhost:8001/docs.
- Python environments: conda (miniforge), **conda-forge only**. No automated tests: check imports, then the running stack.
- The HTTP API is used by `frontend/` and `chrome_extension/`: check both before changing routes, statuses or response fields. Don't modify the database schema without discussing it.
- Layering: `controllers/` (routes, domain exception → HTTP status), `services/` (logic, queries), `models/` / `schemas/`. Uncaught domain exceptions are mapped by fallback handlers in `main.py`.
- Never expose other users' emails (use `PublicUserSchema`); `invitation_code` only goes to lexicon admins (`LexiconSchema.from_entity`).
- Video files are only accessed through `app/video_storage.py`, conversions only through `app/media_client.py` (no ffmpeg in the backend).
- Use `logging`, not `print`. Settings go in `app/config.py` (and the `.env.example` files, and `compose.yml` if needed).

## Frontend commands (run in `frontend/`)

- `pnpm dev` — dev server. Needs the API URL in `.env` (`PUBLIC_API_HOST`, `PUBLIC_FRONT_HOST`).
- `pnpm build` — static build into `build/`. Must pass after any change.
- `pnpm check` — `svelte-check` with `checkJs`. It reports many older errors (loosely typed services, stores, forms): don't add new ones in the files you touch, and don't treat the existing ones as part of an unrelated task.
- No tests, no linter.

## Frontend conventions

- **Svelte 5 only** in new or edited code: runes (`$state`, `$derived`, `$props`, `$bindable`, `$effect`), snippets and `{@render}`, event attributes (`onclick`). No `export let`, `$:`, `on:` directives or `<slot>`.
- **Use the Svelte MCP server** when writing Svelte code: look up docs with `list-sections` / `get-documentation`, and run `svelte-autofixer` on every edited component.
- **JavaScript + JSDoc, no TypeScript files.** Document like a published project:
  - components start with an `<!-- @component -->` header (short description + usage example);
  - props get a `@typedef {Object} Props` with one `@property` per prop, applied with `/** @type {Props} */` on `$props()`;
  - functions get a description, `@param` and `@returns`; state gets `@type`. Reuse typedefs with `import('...').Type`.
- **Naming:** `snake_case` for props, callbacks (`on_word_added`), state and functions; kebab-case for new file names.
- 4 spaces in `.svelte` / `.js` files. UI strings are in French, code and comments in English.
- Keep components simple: API calls live in `src/lib/services/*.service.js`, data classes in `src/lib/entities/`.

## Frontend errors and loading

Every failure reaching a component is an `AppError` (`src/lib/errors/app-error.js`) whose `message` is French and safe to display: `NetworkError` (server unreachable / offline) or `ApiError` (error status, with `status` and the raw FastAPI `details`). Branch on `instanceof` or `error.status`, never on message texts.

- **Services** don't catch errors and don't touch the UI: they give their French messages per status to `send_request({ ..., error_messages: { 403: '…', 404: '…' } })`; other statuses get `DEFAULT_ERROR_MESSAGES`. A 401 on an authenticated request signs the user out ("session expirée").
- **Components** run service calls through `AsyncTask` (`src/lib/utils/async-task.svelte.js`): `const task = new AsyncTask(service_fn)`, then `task.run(...args)` (never rejects, resolves to `true` / `false`) and the reactive `task.pending`, `task.error`, `task.result`. Only the latest run updates the state (no stale search results).
  - Loads: `new AsyncTask(fn, { report: false })` + `<TaskStatus task={…} on_retry={…} />` (`components/feedback/`: spinner, error with "Réessayer").
  - Forms: `new AsyncTask(fn, { report: false })` + `<LoadingButton loading={task.pending}>` + inline `task.error.message` (fields highlighted from `error.status`).
  - Actions with no place for a message (row buttons, words, downloads): default `AsyncTask`, or `try/catch` + `report_error(error)` (`src/lib/errors/report-error.js`): a danger notification.
- No promise without handling (`.catch()` with no argument does nothing). Long operations must be visible: spinner on the button, or a persistent notification (`notifications.add(text, 'info', null)`, then `notifications.remove(id)`).
- Safety nets, nothing to do in components: `<svelte:boundary>` and `onunhandledrejection` in the root layout; `handleError` in `src/hooks.client.js` + `src/routes/+error.svelte` for `load` errors (a `load` can let its `AppError` propagate).
- Widgets show their own errors (camera, recording, video) and report them through `on_error`. Library changes requested by the app are listed in `../sign-language-widgets/CHANGES.md`.

## SvelteKit 3 specifics

- There is **no `svelte.config.js`** anymore: the SvelteKit options are passed to `sveltekit({...})` in `frontend/vite.config.js`.
- `$app/environment` is now `$app/env` (`browser`, `dev`, `building`).
- Environment variables are declared in `frontend/src/env.js` (`defineEnvVars`) and imported from `$app/env/public`. Add new variables there; `$env/static/public` no longer works.
- `$lib` is no longer built in: it is kept through `alias: { $lib: 'src/lib' }` in `vite.config.js`. That option is deprecated (SvelteKit prints a warning, and a `"paths" was overwritten` notice for `jsconfig.json`); the replacement is `#lib` subpath imports (`"imports"` in `package.json`), not migrated yet.

## The `sign-language-widgets` library

Video, sign and tag components come from the sibling repo `../sign-language-widgets` (v3), linked with pnpm: `"sign-language-widgets": "link:..\\..\\sign-language-widgets"`.

- The link resolves to the library's **`dist/`** folder, which is gitignored: after changing the library, run `pnpm build` there. Its own `AGENTS.md` documents every component.
- `frontend/src/routes/+layout.svelte` imports `sign-language-widgets/global.css` (required: rem scale, theme variables) before `app.css`. Don't import `base.css`: its margin reset and font conflict with Bootstrap.
- Widgets take **plain data, not MOSI entities**. Convert with `frontend/src/lib/entities/sign-item.js`:
  - `to_sign_item(entry, { highlighted })`: `LexiconEntry` → `SignItem` `{ id, src, words, editable, highlighted }`;
  - `to_tag_items(words)`: `{ id, word }[]` → `TagItem[]` `{ id, text }`.
- Widgets report through `on_*` callback props; the app owns the data and updates it in the callbacks (usually an API call, then a refetch).
- `SignCard` (one sign): flat props (`src`, `words`, `editable`); word callbacks `on_word_added(text)`, `on_word_updated(word_id, text)`, `on_word_deleted(word_id)` don't receive the sign id, so close over it. It has no `fluid` prop: set `--card-max-width: 100%` on a wrapper to let it fill its container.
- `SignGroup` (grid / list of signs): the word callbacks get the `SignItem` first. Buttons are written by the app in the `video_actions_left(sign)`, `video_actions_right(sign)` and `actions(sign)` snippets, with `VideoAction` and the library icons. Downloads use a separate `VideoDownloadDialog`. See `frontend/src/lib/components/signs/interaction/sign-search.svelte`.
- `VideoRecorder` (`bind:status`, `on_recorded(blob)`) and `VideoImporter` (`bind:file`) go inside a `MediaCard`; `TagList` works on `TagItem`s with ids. See `frontend/src/lib/components/sign-creation.svelte`.
- Recorded blobs have MIME types such as `video/webm;codecs=vp9`: strip the parameters before giving the type to `upload_new_sign` (it derives the file extension from it).

## Known leftovers

- Unused legacy components still in Svelte 4 syntax, replaced by the library and safe to delete once confirmed: `frontend/src/lib/components/signs/display/many/*`, `signs/display/one/{sign-card,sign-list-item,sign-preview,sign-modal}.svelte`, `signs/words/sign-word.svelte`, `signs/interaction/{sign-actions,sign-action,update_sign_words}.svelte`. (`sign-sharing-list.svelte` and `sign-sharing-row.svelte` in `display/one/` are used.)
- `frontend/Dockerfile` installs with `npm ci` from `package-lock.json`, which is stale (it pins `sign-language-widgets` 1.0.27 from GitHub and SvelteKit 2). npm can't resolve the pnpm `link:` either, so the Docker build of the frontend needs rework before the next deployment.
- The app overrides the root font size (`65.2%` in `app.css`) while the widgets are designed for `62.5%`: they render slightly larger than in the library demos.
