class SaveError(ValueError):
    """Base error for rejected save input."""


class IntegrityError(SaveError):
    """Invalid or incomplete gzip member."""


class SizeLimitError(SaveError):
    """Input exceeds the configured size limit."""


class UnsupportedFormatError(SaveError):
    """Unrecognized scenario header."""
