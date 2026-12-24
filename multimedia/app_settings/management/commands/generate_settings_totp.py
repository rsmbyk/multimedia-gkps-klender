from django.core.management.base import BaseCommand

from multimedia.app_settings import totp


class Command(BaseCommand):
    help = 'Generate a fresh Base32 TOTP secret and otpauth:// URI for APP_SETTINGS_TOTP_SECRET.'

    def add_arguments(self, parser):
        parser.add_argument('--issuer', default=totp.DEFAULT_ISSUER, help='Authenticator issuer label.')
        parser.add_argument(
            '--label',
            default=totp.DEFAULT_ACCOUNT,
            help='Optional authenticator account suffix (omit for single-label URI).',
        )

    def handle(self, *args, **options):
        secret = totp.generate_secret()
        manual_key = totp.format_manual_key(secret)
        uri = totp.build_otpauth_uri(secret, account=options['label'], issuer=options['issuer'])
        self.stdout.write(f'APP_SETTINGS_TOTP_SECRET={secret}')
        self.stdout.write(f'Manual setup key: {manual_key}')
        self.stdout.write(f'Provisioning URI: {uri}')
        self.stdout.write(
            'Set APP_SETTINGS_TOTP_SECRET in your deployment environment; '
            'nothing was written to the database.'
        )
