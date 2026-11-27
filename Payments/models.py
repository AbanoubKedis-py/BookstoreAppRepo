from django.db import models

# import MonyField from django-money
from djmoney.models.fields import MoneyField
from Users.models import ExtendedUser
from django.utils.translation import gettext_lazy as _

from .custom_db_fields import WalletStatus, TransactionStatus, TransactionType
from .custom_queryset_db import WalletQuerySet, TransactionQuerySet
from .validators import validate_uploaded_account_wallet_documents
import uuid


# Method used by models
def upload_user_account_wallet_documents(user , filename):
    """_summary_

    Args:
        user: take the username (Primary key)
        filename: take the photo

    Returns:
        a new path to store the image of the user profile
    """
    # return u'users_media/%s/images/%s/%s' % (str(user.username), str(timezone.now().strftime("/%Y/%m/%d")).replace('.' , '/'), filename)
    return f"""payments_media/documents/{user.username}/{filename}"""


# Create you model manager here
class WalletManager(models.Manager):
    """Integrates custom QuerySet into the default Model Manager."""
    
    def get_queryset(self):
        return WalletQuerySet(self.model, using=self._db)

    # Exposed proxy methods on the Manager
    def active_and_usable(self):
        return self.get_queryset().active_and_usable()

    def restricted_or_frozen(self):
        return self.get_queryset().restricted_or_frozen()

    def de_activated(self):
        return self.get_queryset().de_activated()


class TransactionManager(models.Manager):
    def get_queryset(self):
        return TransactionQuerySet(self.model, using=self._db)

    def completed(self):
        return self.get_queryset().completed()

    def pending(self):
        return self.get_queryset().pending()

# Create your models here.

class AccountWallet(models.Model):
    wallet_id = models.UUIDField(primary_key=True, editable=False, default=uuid.uuid4)
    user = models.OneToOneField(ExtendedUser, on_delete=models.CASCADE, related_name="user_account_wallet")
    wallet_balance = MoneyField(verbose_name=_("Wallet Balance"), help_text=_("This is the current wallet balance"),
                                max_digits=14, decimal_places=2, default_currency='USD')
    wallet_status = models.CharField(
        max_length=20,
        choices=WalletStatus.choices,
        default=WalletStatus.UNVERIFIED,
        verbose_name=_("Wallet Status"),
        help_text=_("Current operational status of the account wallet.")
    )
    wallet_documents = models.FileField(upload_to=upload_user_account_wallet_documents, validators=[validate_uploaded_account_wallet_documents], verbose_name=_("Upload Wallet Documents"), help_text=_("Upload you wallet documents"), blank=False, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = WalletManager()

    class Meta:
        verbose_name = _("Wallet")
        verbose_name_plural = _("Wallets")

    def __str__(self):
        return _("%(username)s's wallet (%(balance)d %(currency)s)") % {"username": self.user.username, "balance": self.wallet_balance.amount, "currency": self.wallet_balance.currency}


    @property
    def status_description(self):
        """Allows access to the description directly on a wallet instance."""
        return WalletStatus.get_description(self.wallet_status) 


# Transactions Tables
class Transaction(models.Model):
    # PROTECT prevents deleting a wallet if it has transaction history (critical for auditing)
    account_wallet = models.ForeignKey(
        AccountWallet,
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name=_('Wallet'),
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
        db_index=True,
        verbose_name=_('Transaction Type'),
    )
    # Automatically creates `amount` and `amount_currency` columns via django-money
    amount = MoneyField(
        max_digits=14,
        decimal_places=2,
        default_currency='USD',
        verbose_name=_('Amount'),
    )
    status = models.CharField(
        max_length=20,
        choices=TransactionStatus.choices,
        default=TransactionStatus.PENDING,
        db_index=True,
        verbose_name=_('Status'),
    )
    # Unique reference / idempotency key to prevent duplicate processing
    reference_id = models.CharField(
        max_length=100,
        unique=True,
        default=uuid.uuid4,
        db_index=True,
        verbose_name=_('Reference ID'),
        help_text=_('Unique ID for tracking, external orders, or idempotency.'),
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Description'),
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = TransactionManager()

    class Meta:
        verbose_name = _('Transaction')
        verbose_name_plural = _('Transactions')
        ordering = ['-created_at']
        indexes = [
            # Optimizes fetching a specific user's transaction history sorted by date
            models.Index(fields=['account_wallet', '-created_at']),
            models.Index(fields=['account_wallet', 'status']),
        ]

    def __str__(self):
        return f"{self.get_transaction_type_display()} | {self.amount} | {self.status}"

    @property
    def status_description(self):
        return TransactionStatus.get_description(self.status)

    @property
    def type_description(self):
        return TransactionType.get_description(self.transaction_type)
