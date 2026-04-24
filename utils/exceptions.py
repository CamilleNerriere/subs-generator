class ProcessingError(Exception):
    """Generic Exception durong internal process."""
    pass

class AudioProcessingError(ProcessingError):
    """Exception during transcription or audio treatment."""
    pass

class InvalidInputError(ProcessingError):
    """Exception during input validation."""
    pass

class InvalidContentTypeError(ProcessingError):
    """Exception during content type validation."""
    pass