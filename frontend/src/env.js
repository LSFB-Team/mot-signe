import { defineEnvVars } from '@sveltejs/kit/env'

/**
 * Environment variables of the frontend (see `.env`), importable from `$app/env/public`.
 *
 * Both are public (they end up in the browser) and static (inlined at build time,
 * as the app is deployed as static files).
 */
export const variables = defineEnvVars({
    PUBLIC_API_HOST: {
        public: true,
        static: true,
        description: 'Base URL of the MOSI REST API (without trailing slash)',
    },
    PUBLIC_FRONT_HOST: {
        public: true,
        static: true,
        description: 'Public URL of this frontend',
    },
})
