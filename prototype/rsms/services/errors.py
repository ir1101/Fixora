"""Errors raised by the service layer."""


class ValidationError(Exception):
    """Input broke one or more business rules. `errors` maps field names to messages."""

    def __init__(self, errors):
        super().__init__("; ".join(errors.values()))
        self.errors = errors


class NotFoundError(Exception):
    """The requested record does not exist."""


class ForbiddenError(Exception):
    """The user's role may not do this (BR3)."""
