from django.db import models
from django.utils.translation import gettext_lazy as _


# Create custom DB field Here

# Fro account wallet
class WalletStatus(models.TextChoices):
    """
    Status lifecycle options for an Account Wallet.
    Format: VALUE = 'db_value', _('Admin & Code Label')
    """

    UNVERIFIED = 'unverified', _("Unverified")
    ACTIVE = 'active', _("Active")
    FROZEN = 'frozen', _("Frozen")
    RESTRICTED = 'restricted', _("Restricted")
    DORMANT = 'dormant', _("Dormant")
    SUSPENDED = 'suspended', _("Suspended")
    CLOSED = 'closed', _("Closed")
    ABANDONED = 'abandoned', _("Abandoned")

    @classmethod
    def get_description(cls, status_value):
        """
        Returns an administrative/internal description for the Django Admin Panel.
        """
        descriptions = {
            cls.UNVERIFIED: _(
                "The wallet is newly created but requires Identity Verification (KYC/AML) or contact verification. "
                "Deposit or withdrawal capability may be restricted."
            ),
            cls.ACTIVE: _(
                "The wallet is fully operational. The user can deposit, withdraw, transfer, and make payments."
            ),
            cls.FROZEN: _(
                "Temporarily locked by the user or system (e.g., failed logins, lost device). "
                "No funds can move in or out until manually unfrozen."
            ),
            cls.RESTRICTED: _(
                "Partial limitation. Usually allows incoming funds (deposits, refunds) but "
                "blocks outgoing payments or withdrawals due to a pending dispute or compliance check."
            ),
            cls.DORMANT: _(
                "Inactive for a long period (e.g., 6+ months). Moving back to 'Active' "
                "requires re-authentication or simple user activity."
            ),
            cls.SUSPENDED: _(
                "Forcefully deactivated by admins due to suspected fraud, Chargebacks, or Terms of Service violations. "
                "Transaction access is strictly disabled."
            ),
            cls.CLOSED: _(
                "The user voluntarily deactivated this wallet. It contains zero balance and cannot be reused, "
                "preserved strictly for historical audit compliance."
            ),
            cls.ABANDONED: _(
                "No longer in use and contains unclaimed property. Held for compliance/escheatment processes."
            ),
        }
        return descriptions.get(status_value, _("No description available."))

# For transactions
class TransactionStatus(models.TextChoices):
    PENDING = 'pending', _('Pending')
    COMPLETED = 'completed', _('Completed')
    FAILED = 'failed', _('Failed')

    @classmethod
    def get_description(cls, status_value):
        descriptions = {
            cls.PENDING: _(
                "The transaction has been initiated and is waiting for payment gateway confirmation "
                "or internal processing. The wallet balance has not been finalized yet."
            ),
            cls.COMPLETED: _(
                "The transaction was successfully processed and settled. "
                "The wallet balance reflects this movement of funds."
            ),
            cls.FAILED: _(
                "The transaction could not be completed (e.g., declined card, gateway error, "
                "or insufficient funds). No funds were added or deducted."
            ),
        }
        return descriptions.get(status_value, _("No description available."))

class TransactionType(models.TextChoices):
    DEPOSIT = 'deposit', _('Deposit')
    WITHDRAWAL = 'withdrawal', _('Withdrawal')
    PURCHASE = 'purchase', _('Purchase')
    REFUND = 'refund', _('Refund')

    @classmethod
    def get_description(cls, type_value):
        descriptions = {
            cls.DEPOSIT: _(
                "Adds funds into the user's wallet from an external payment method "
                "(e.g., credit card, bank transfer, or payment gateway top-up)."
            ),
            cls.WITHDRAWAL: _(
                "Moves funds out of the user's wallet to an external destination "
                "such as a bank account or payout method."
            ),
            cls.PURCHASE: _(
                "Deducts funds from the user's wallet to pay for an order, product, "
                "or service within the platform."
            ),
            cls.REFUND: _(
                "Returns funds back into the user's wallet from a previously completed "
                "purchase or canceled order."
            ),
        }
        return descriptions.get(type_value, _("No description available."))
