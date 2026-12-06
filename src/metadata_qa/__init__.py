"""Metadata QA demonstration: validation and evaluation of structured outputs on synthetic records."""

__version__ = "0.1.0"


class DataError(Exception):
    """Input files or annotations are wrong in a way that makes evaluation meaningless.

    Raised instead of guessing: duplicate or missing IDs, mismatched record sets,
    invalid annotations, unknown labels in the reference, missing files or settings.
    Problems in a model output are not DataErrors; they are recorded as invalid outputs.
    """
