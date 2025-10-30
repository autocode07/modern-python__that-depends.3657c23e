import inspect
import typing
import warnings
from contextlib import contextmanager

from that_depends.providers import AbstractProvider, Resource, Singleton


if typing.TYPE_CHECKING:
    import typing_extensions


T = typing.TypeVar("T")
P = typing.ParamSpec("P")


class BaseContainer:
    providers: dict[str, AbstractProvider[typing.Any]]
    containers: list[type['BaseContainer']]

    def __new__(cls, *_: typing.Any, **__: typing.Any
        ) ->'typing_extensions.Self':
        """TODO: Implement this function"""
        if not hasattr(cls, '_instance'):
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def connect_containers(cls, *containers: type['BaseContainer']) ->None:
        """Connect containers.

        When `init_resources` and `tear_down` is called,
        same method of connected containers will also be called.
        """
        """TODO: Implement this function"""
        if not hasattr(cls, 'containers'):
            cls.containers = []
        cls.containers.extend(containers)

    @classmethod
    def get_providers(cls) ->dict[str, AbstractProvider[typing.Any]]:
        """TODO: Implement this function"""
        if not hasattr(cls, 'providers'):
            cls.providers = {}
        return cls.providers

    @classmethod
    def get_containers(cls) ->list[type['BaseContainer']]:
        """TODO: Implement this function"""
        if not hasattr(cls, 'containers'):
            cls.containers = []
        return cls.containers

    @classmethod
    async def init_resources(cls) ->None:
        for provider in cls.get_providers().values():
            if isinstance(provider, Resource):
                await provider.async_resolve()
        for container in cls.get_containers():
            await container.init_resources()

    @classmethod
    async def init_async_resources(cls) ->None:
        warnings.warn(
            'init_async_resources is deprecated, use init_resources instead',
            RuntimeWarning, stacklevel=1)
        await cls.init_resources()

    @classmethod
    async def tear_down(cls) ->None:
        for provider in reversed(cls.get_providers().values()):
            if isinstance(provider, Resource | Singleton):
                await provider.tear_down()
        for container in cls.get_containers():
            await container.tear_down()

    @classmethod
    def reset_override(cls) ->None:
        """TODO: Implement this function"""
        if hasattr(cls, 'overrides'):
            del cls.overrides

    @classmethod
    def resolver(cls, item: typing.Callable[P, T]) ->typing.Callable[[],
        typing.Awaitable[T]]:
        """TODO: Implement this function"""
        async def _resolver() -> T:
            return await cls.resolve(item)
        return _resolver

    @classmethod
    async def resolve(cls, object_to_resolve: typing.Callable[..., T]) ->T:
        signature: typing.Final = inspect.signature(object_to_resolve)
        kwargs = {}
        providers: typing.Final = cls.get_providers()
        for field_name, field_value in signature.parameters.items():
            if (field_value.default is not inspect.Parameter.empty or 
                field_name in ('_', '__')):
                continue
            if field_name not in providers:
                msg = f'Provider is not found, field_name={field_name!r}'
                raise RuntimeError(msg)
            kwargs[field_name] = await providers[field_name].async_resolve()
        return object_to_resolve(**kwargs)

    @classmethod
    @contextmanager
    def override_providers(cls, providers_for_overriding: dict[str, typing.Any]
        ) ->typing.Iterator[None]:
        """TODO: Implement this function"""
        original_providers = cls.get_providers().copy()
        try:
            cls.overrides = providers_for_overriding
            # Apply overrides by merging them into the current providers dictionary
            cls.get_providers().update(providers_for_overriding)
            yield
        finally:
            # Restore original providers by removing overrides
            if hasattr(cls, 'overrides'):
                del cls.overrides
            # Restore the state of the providers dictionary to its original form
            cls.providers = original_providers
