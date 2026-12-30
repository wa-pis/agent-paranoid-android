"""Trino configuration error identity below configuration/authentication composition."""


class TrinoConfigurationError(ValueError):
    """Raised when Trino safety boundaries are not explicitly configured."""


# Retain the historical qualified exception path, including pickle handoffs.
TrinoConfigurationError.__module__ = "test_data_agent.trino_config"
