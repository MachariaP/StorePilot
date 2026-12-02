from django.utils.text import slugify


def unique_slug(instance, text):
    """A slug of `text` that no other row of the same model uses."""
    base = slugify(text)[:480] or 'item'
    others = type(instance).objects.exclude(pk=instance.pk)
    slug, n = base, 1
    while others.filter(slug=slug).exists():
        n += 1
        slug = f'{base}-{n}'
    return slug
