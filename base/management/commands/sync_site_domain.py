"""Keep django.contrib.sites in sync with the host the app is actually served on.

Migration 0003 seeds the Site row, but a data migration only ever runs once: if
the database is reused by a new Render service (or the service URL changes), the
Site row keeps pointing at the old, dead hostname and allauth builds OAuth
callback URLs from stale data. render.sh runs this command on every boot, after
migrate, so the row always matches settings.SITE_DOMAIN — which resolves to
SITE_DOMAIN, else Render's injected RENDER_EXTERNAL_HOSTNAME.

Because the domain is environment configuration, this command is authoritative:
editing it in /admin/sites/ will be reverted on the next boot. Pin a custom
domain with the SITE_DOMAIN environment variable instead.
"""

from django.conf import settings
from django.core.management.base import BaseCommand

SITE_NAME = 'CollabStudy'


class Command(BaseCommand):
    help = "Point django.contrib.sites at settings.SITE_DOMAIN (idempotent)."

    def handle(self, *args, **options):
        # Imported here, not at module scope, so the command file stays safe to
        # load before django.setup() has populated the app registry.
        from django.contrib.sites.models import Site

        domain = settings.SITE_DOMAIN
        if not domain:
            self.stderr.write('SITE_DOMAIN is empty; leaving the Site row alone.')
            return

        site, created = Site.objects.update_or_create(
            id=settings.SITE_ID,
            defaults={'domain': domain, 'name': SITE_NAME},
        )
        verb = 'Created' if created else 'Updated'
        self.stdout.write(f'{verb} Site {site.id}: domain={site.domain} name={site.name}')
