from django.core.files.storage import FileSystemStorage


class LinkableFileSystemStorage(FileSystemStorage):
    """Uploads on disk, as usual; a stored name that is already an https address is used as it is.

    Only data loaded by hand (the demo catalogue) can hold such a name: uploaded file names lose ':' and '/'.
    """

    def url(self, name):
        return name if name.startswith('https://') else super().url(name)
