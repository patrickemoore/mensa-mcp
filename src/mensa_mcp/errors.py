"""Errors that tools report to the user as they are."""


class SourceError(Exception):
    """A menu source could not be reached or returned something we can't read."""


class UnknownMensaError(LookupError):
    """No canteen matches the name or id given."""
