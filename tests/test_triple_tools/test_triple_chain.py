import itertools

import pytest
from rdflib import Namespace

from lodkit import TripleChain, ttl
from lodkit.types import Triple
from tests.test_triple_tools.helpers import canonical_triples

ex = Namespace("https://example.com/")

t1 = ttl(ex.s, (ex.p, ex.o))
t2 = ttl(ex.s, (ex.p2, ex.o2))
t3 = ttl(ex.s, (ex.p3, ex.o3))


def generate_chain_params() -> list[TripleChain]:
    return [
        TripleChain(t1, t2, t3),
        TripleChain(t1, t2).chain(t3),
        TripleChain(t1).chain(t2, t3),
        TripleChain().chain(t1, t2, t3),
        TripleChain().chain(t1, t2, t3).chain(),
        TripleChain().chain(t1, t2).chain(t3),
        TripleChain().chain(t1).chain(t2, t3),
        TripleChain().chain().chain(t1, t2, t3),
        TripleChain(t1).chain(t2).chain(t3),
        TripleChain().chain_from_iterable([t1, t2, t3]),
        TripleChain().chain_from_iterable([t1, t2, t3]).chain_from_iterable([]),
        TripleChain().chain_from_iterable([]).chain_from_iterable([t1, t2, t3]),
        TripleChain(t1).chain_from_iterable([t2, t3]),
        TripleChain(t1).chain_from_iterable([t2]).chain_from_iterable([t3]),
        TripleChain(t1).chain_from_iterable(iter([t2, t3])),
        TripleChain(t1).chain_from_iterable(t for t in (t2, t3)),
        TripleChain(t1).chain(t2).chain_from_iterable([t3]),
        TripleChain(t1).chain_from_iterable([t2]).chain(t3),
    ]


@pytest.mark.parametrize("chain", generate_chain_params())
def test_basic_triple_chain(chain):
    """Chain ttl objects and check if chains contain the same triples."""

    triples = ttl(ex.s, (ex.p, ex.o), (ex.p2, ex.o2), (ex.p3, ex.o3))
    assert list(chain) == list(triples)


@pytest.mark.parametrize("chain", generate_chain_params())
def test_basic_triple_chain_to_graph(chain):
    """Chain ttl objects and check if chains contain the same triples."""

    triples = ttl(ex.s, (ex.p, ex.o), (ex.p2, ex.o2), (ex.p3, ex.o3))
    assert canonical_triples(triples.to_graph()) == canonical_triples(chain.to_graph())


@pytest.mark.parametrize("chain", generate_chain_params())
def test_basic_triple_chain_exhaustion(chain):
    """Check that a given chain is exausted after a call to to_graph."""

    assert chain.to_graph()
    assert not chain.to_graph()

    with pytest.raises(StopIteration):
        next(chain)

    msg = "Graph object '.+' is empty. This might indicate an exhausted iterator."
    with pytest.warns(UserWarning, match=msg):
        chain.to_graph()


def test_chain_from_iterable_laziness():
    """Check that chain_from_iterable does not eagerly consume an infinite iterable."""

    chain: TripleChain = TripleChain(t1).chain_from_iterable(itertools.repeat(t2))
    expected: list[Triple] = [*t1, *t2, *t2]

    assert isinstance(chain, TripleChain)
    assert list(itertools.islice(chain, 3)) == expected
