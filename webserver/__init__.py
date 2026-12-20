"""Keep data services usable without starting Flask or scanning generated parts."""


def create_app(config_overrides=None):
    from webserver.app import create_app as factory

    return factory(config_overrides)


__all__ = ["create_app"]
