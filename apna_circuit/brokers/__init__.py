"""All the brokers this app can talk to, behind one shape. See base.py for how to add another."""
from .base import Broker, BrokerError, Fill, closed
from .dhan import Dhan
from .dummy import Dummy
from .sample import Sample
from .upstox import Upstox
from .zerodha import Zerodha

ALL: dict[str, Broker] = {b.kind: b for b in (Sample(), Dummy(), Dhan(), Zerodha(), Upstox())}


def ready() -> list[dict]:
    """The test connections that are set up on this server, for the page."""
    return [{"kind": b.kind, "name": b.name, "reads": b.reads} for b in ALL.values() if not b.made_up and b.ready()]


__all__ = ["ALL", "Broker", "BrokerError", "Fill", "closed", "ready"]
