from django.apps import AppConfig


class AccountConfig(AppConfig):
    name = 'account'
    label='custom_account'
    verbose_name='Account'

    def ready(self):
        import account.signals