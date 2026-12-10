class PotatoError(Exception):
    """Base application error shown safely in the desktop UI."""

class ConfigurationError(PotatoError): pass
class ServiceUnavailable(PotatoError): pass
class UserCancelled(PotatoError): pass
