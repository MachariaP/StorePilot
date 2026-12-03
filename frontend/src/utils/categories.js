// The categories arrive as a tree: { title, slug, children }

export const categoryPath = (categories, slug) => {
  for (const category of categories ?? []) {
    if (category.slug === slug) return [category]
    const below = categoryPath(category.children, slug)
    if (below.length) return [category, ...below]
  }
  return []
}

export const flatCategories = (categories, depth = 0) =>
  (categories ?? []).flatMap((category) => [{ ...category, depth }, ...flatCategories(category.children, depth + 1)])
