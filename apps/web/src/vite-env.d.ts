/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the API, for example http://localhost:8000 (see .env.example). */
  readonly VITE_API_URL: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
