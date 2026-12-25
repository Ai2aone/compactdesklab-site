import { defineCollection, z } from 'astro:content';

const blog = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    pillar: z.string().default('Pillar 1: Small-Space Desks & Chairs'),
    targetKeyword: z.string().optional(),
    coverImage: z.string().optional(),
    faqSchema: z.string().optional(),
  }),
});

export const collections = { blog };
