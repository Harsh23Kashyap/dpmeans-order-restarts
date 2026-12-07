# website

Static site built with Vite. `npm ci && npm run build` writes `dist/` (`index.html`, `404.html`, `data.json`). `build/project_data.py` builds `public/data.json` from validated results only; `npm run check` compares every field back. `tools/check_export.py <export.json>` checks an exported split. `SITE_BASE` sets the base path (default `./`). `npm run preview` serves on 127.0.0.1.
