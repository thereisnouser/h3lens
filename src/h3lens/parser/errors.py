class SaveError(ValueError):
    """Base error for rejected save input."""


class IntegrityError(SaveError):
    """Invalid or incomplete gzip member."""


class SizeLimitError(SaveError):
    """Input exceeds the configured size limit."""


class UnsupportedFormatError(SaveError):
    """Unrecognized scenario header."""


class DecodeError(SaveError):
    """Invalid binary field or bounds."""
