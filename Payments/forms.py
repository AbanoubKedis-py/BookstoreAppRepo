from django import forms
from .models import AccountWallet, Transaction
from .custom_db_fields import WalletStatus, TransactionType, TransactionStatus
from .admin_utils import bind_status_descriptions

class WalletAdminForm(forms.ModelForm):
    class Meta:
        model = AccountWallet
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bind_status_descriptions(
            field=self.fields['wallet_status'],
            choices_cls=WalletStatus,
            target_id='wallet-status-description',
        )

# For transactions
class TransactionAdminForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'status' in self.fields:
            bind_status_descriptions(
                field=self.fields['status'],
                choices_cls=TransactionStatus,
                target_id='transaction-status-description',
            )
        if 'transaction_type' in self.fields:
            bind_status_descriptions(
                field=self.fields['transaction_type'],
                choices_cls=TransactionType,
                target_id='transaction-type-description',
            )