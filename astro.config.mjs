import { readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

const rawRedirects = JSON.parse(
  readFileSync(new URL('./import/redirects.json', import.meta.url), 'utf8'),
);

/** @type {NonNullable<import('astro').AstroUserConfig['redirects']>} */
const redirects = {};
for (const [from, to] of Object.entries(rawRedirects)) {
  if (typeof to === 'string' && from !== to) {
    redirects[from] = { status: 301, destination: to };
  }
}

export default defineConfig({
  site: 'https://suuretseikkailijat.github.io',
  trailingSlash: 'always',
  redirects,
  integrations: [
    sitemap({
      filter: (page) => !page.includes('/404'),
    }),
  ],
});
