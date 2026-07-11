class EmptyConfigError(Exception):
    def __init__(self, message: str | None = None):
        if message is None:
            message = "config is empty"
        super().__init__(message)


class ConfigLoadError(Exception):
    def __init__(self, message: str | None = None):
        if message is None:
            message = "failed to load config"
        super().__init__(message)
