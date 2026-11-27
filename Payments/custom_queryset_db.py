from django.db import models
from .custom_db_fields import WalletStatus


#Create your models queryset here

# For account wallet
class WalletQuerySet(models.QuerySet):
    """Custom queries for finding wallets in specific operational states."""
    
    def active_and_usable(self):
        """Wallets that can make payments and perform transactions freely."""
        return self.filter(wallet_status=WalletStatus.ACTIVE)

    def restricted_or_frozen(self):
        """Wallets requiring administrative or user attention."""
        return self.filter(wallet_status__in=[WalletStatus.FROZEN, WalletStatus.RESTRICTED])

    def de_activated(self):
        """Permanently out of service."""
        return self.filter(wallet_status__in=[WalletStatus.SUSPENDED, WalletStatus.CLOSED, WalletStatus.ABANDONED])


# For transactions
class TransactionQuerySet(models.QuerySet):
    def completed(self):
        return self.filter(status=TransactionStatus.COMPLETED)

    def pending(self):
        return self.filter(status=TransactionStatus.PENDING)

    def failed(self):
        return self.filter(status=TransactionStatus.FAILED)

    def deposits(self):
        return self.filter(transaction_type=TransactionType.DEPOSIT)

    def purchases(self):
        return self.filter(transaction_type=TransactionType.PURCHASE)