import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const entry = z.object({
  title: z.string(),
  date: z.coerce.date(),
  slug: z.string(),
  oldUrl: z.string(),
  kind: z.enum(['post', 'page']),
  categories: z.array(z.string()).optional(),
  categorySlugs: z.array(z.string()).optional(),
  wpId: z.string().optional(),
});

const arkisto = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/arkisto' }),
  schema: entry,
});

const sivut = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/sivut' }),
  schema: entry,
});

export const collections = { arkisto, sivut };
