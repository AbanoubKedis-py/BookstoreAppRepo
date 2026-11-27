import os
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.conf import settings

MAX_PDF_SIZE_MB = settings.ACCOUNT_WALLET_UPLOAD_DOCUMENT_SIZE
FILE_TYPE = settings.ACCOUNT_WALLET_UPLOAD_DOCUMENT_TYPE
MAX_PDF_SIZE_BYTES = MAX_PDF_SIZE_MB * 1024 * 1024  # 5 MB


def validate_uploaded_account_wallet_documents(file, file_type=FILE_TYPE):
    """
    Validates that an uploaded file is a single PDF and does not exceed 5MB.
    """
    # 1. Enforce single file (in case a list/tuple of files is passed)
    if isinstance(file, (list, tuple)):
        if len(file) != 1:
            raise ValidationError(_("Only one file is allowed."))
        file = file[0]

    # 2. Validate file extension
    ext = os.path.splitext(file.name)[1].lower()
    if ext != '.pdf':
        raise ValidationError(_("Only %(file_type)s Files are allowed.") % {file_type: f"{FILE_TYPE[1::]}".upper})

    # 3. Validate file size (max 5MB)
    if file.size > MAX_PDF_SIZE_BYTES:
        raise ValidationError(
            _("File size must not exceed %(max_mb)sMB."),
            params={'max_mb': MAX_PDF_SIZE_MB},
        )

    # 4. Verify PDF magic bytes (prevents renamed .exe/.jpg spoofing)
    initial_pos = file.tell()
    file.seek(0)
    header = file.read(5)
    file.seek(initial_pos)  # Reset pointer so Django can save the file

    if FILE_TYPE == '.pdf':
        if header != b'%PDF-':
            raise ValidationError(_("Invalid PDF file content."))