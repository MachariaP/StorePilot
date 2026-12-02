from django.core.management.base import BaseCommand

from store.payments import reconcile


class Command(BaseCommand):
    help = 'Record payments whose buyers never came back. Run every few minutes.'

    def handle(self, *args, **options):
        self.stdout.write(f'{reconcile()} order(s) newly paid.')
