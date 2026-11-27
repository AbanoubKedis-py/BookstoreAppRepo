from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import AccountWallet, Transaction
from .custom_db_fields import WalletStatus, TransactionStatus, TransactionType
from .forms import WalletAdminForm, TransactionAdminForm



@admin.register(AccountWallet)
class WalletAdmin(admin.ModelAdmin):
    form = WalletAdminForm
    list_display = ('user', 'wallet_balance', 'wallet_status', 'updated_at')
    list_filter = ('wallet_status', 'wallet_balance_currency')
    search_fields = ('user__username', 'user__email')
    
    # Read-only fields in the detailed viewing page
    readonly_fields = ('created_at', 'updated_at','admin_status_description',)

    fieldsets = (
        (None, {
            'fields': ('user', 'wallet_balance')
        }),
        (_("Status & Audit"), {
            'fields': ('wallet_status', 'admin_status_description'),
            'description': "Understand how each status restricts wallet functionality before changing it."
        }),
        (_("System Timestamps"), {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    @admin.display(description="Status Operational Rules")
    def admin_status_description(self, obj):
        """Displays the description for the current wallet status in the detail panel."""
        current = obj.wallet_status if obj and obj.pk else WalletStatus.UNVERIFIED
        return format_html(
            '<div id="wallet-status-description" style="max-width: 600px; line-height: 1.5;">{}</div>',
            WalletStatus.get_description(current),
        )

    class Media:
        js = ('js/admin_js/status_description_admin.js',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    form = TransactionAdminForm
    list_display = (
        'reference_id',
        'account_wallet',
        'transaction_type',
        'amount',
        'status',
        'created_at',
    )
    list_filter = ('status', 'transaction_type', 'amount_currency', 'created_at')
    search_fields = ('reference_id', 'account_wallet__user__username', 'description')

    fieldsets = (
        ('Transaction Details', {
            'fields': (
                'account_wallet',
                'transaction_type',
                'admin_type_description',
                'amount',
                'reference_id',
                'description',
            ),
        }),
        ('Status & Audit', {
            'fields': ('status', 'admin_status_description'),
            'description': 'Review the status impact before updating a transaction.',
        }),
        ('System Timestamps', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        base_readonly = (
            'admin_type_description',
            'admin_status_description',
            'created_at',
            'updated_at',
        )
        # Lock financial fields after creation; keep them editable when adding a new Transaction
        if obj:
            return (
                'account_wallet',
                'transaction_type',
                'amount',
                'reference_id',
                'description',
                *base_readonly,
            )
        return base_readonly

    @admin.display(description='Type Operational Rules')
    def admin_type_description(self, obj):
        current = obj.transaction_type if obj and obj.pk else TransactionType.DEPOSIT
        return format_html(
            '<div id="transaction-type-description" style="max-width: 600px; line-height: 1.5;">{}</div>',
            TransactionType.get_description(current),
        )

    @admin.display(description='Status Operational Rules')
    def admin_status_description(self, obj):
        current = obj.status if obj and obj.pk else TransactionStatus.PENDING
        return format_html(
            '<div id="transaction-status-description" style="max-width: 600px; line-height: 1.5;">{}</div>',
            TransactionStatus.get_description(current),
        )

    def has_delete_permission(self, request, obj=None):
        return False

    class Media:
        js = ('js/admin_js/status_description_admin.js',)
    
