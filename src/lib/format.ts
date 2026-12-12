export function formatDate(date: Date): string {
  return new Intl.DateTimeFormat('fi-FI', {
    day: 'numeric',
    month: 'numeric',
    year: 'numeric',
  }).format(date);
}

export function byDateDesc<T extends { data: { date: Date } }>(a: T, b: T): number {
  return b.data.date.valueOf() - a.data.date.valueOf();
}

type Grouped<T> = { title: string; slug: string; posts: T[] };

export function groupPosts<T extends { data: { date: Date; categories?: string[]; categorySlugs?: string[] } }>(
  posts: T[],
): Grouped<T>[] {
  const groups = new Map<string, Grouped<T>>();
  for (const post of posts) {
    const title = post.data.categories?.[0] ?? 'Yleinen';
    const slug = post.data.categorySlugs?.[0] ?? 'yleinen';
    const group = groups.get(slug) ?? { title, slug, posts: [] };
    group.posts.push(post);
    groups.set(slug, group);
  }
  return [...groups.values()].sort((a, b) => {
    if (a.slug === 'yleinen') return 1;
    if (b.slug === 'yleinen') return -1;
    return b.posts[0].data.date.valueOf() - a.posts[0].data.date.valueOf();
  });
}
