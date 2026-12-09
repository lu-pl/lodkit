import itertools
from collections.abc import Iterable
from typing import Self

from lodkit.triple_tools.utils import _ToGraphMixin
from lodkit.types import Triple


class TripleChain(itertools.chain[Triple], _ToGraphMixin):
    """A simple itertools.chain for chaining lodkit._Triple iterables.

    TripleChain implements a fluid chain interface,
    i.e TripleChain objects can be chained repeatedly.

    TripleChain also exposes a to_graph method that generates a Graph
    from the triples stored in the TripleChain.
    Note that calling to_graph exhausts the TripleChain object.
    """

    def chain(self, *others: Iterable[Triple]) -> Self:
        return self.__class__(self, *others)

    def chain_from_iterable(self, others: Iterable[Iterable[Triple]]) -> Self:
        """Fluent counterpart of itertools.chain.from_iterable.

        Note that, unlike the inherited from_iterable classmethod,
        this method prepends the current chain to others.
        Like from_iterable, others is evaluated lazily.
        """
        return self.__class__(self, itertools.chain.from_iterable(others))
