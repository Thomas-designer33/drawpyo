import pytest

from drawpyo.diagram_types._graph_layout import (
    _find_orthogonal_route,
    _Rectangle,
    _RouteOccupancy,
    layout_directed_graph,
    strongly_connected_components,
)


def test_layout_handles_a_chain_deeper_than_the_default_recursion_limit():
    nodes = [f"n{i:04d}" for i in range(1100)]
    edges = list(zip(nodes, nodes[1:]))

    positions = layout_directed_graph(
        nodes,
        edges,
        dict.fromkeys(nodes, (40, 20)),
        direction="right",
        layer_spacing=60,
        node_spacing=40,
        component_spacing=40,
    )

    assert positions == {node: (i * 100, 0) for i, node in enumerate(nodes)}

    edges.append((nodes[-1], nodes[0]))
    assert strongly_connected_components(nodes, edges) == (tuple(nodes),)


def test_components_distinguish_active_members_from_completed_components():
    # b has finished its DFS but is still on the component stack when c visits it.
    edges = [("a", "b"), ("b", "a"), ("a", "c"), ("c", "b"), ("d", "b")]

    assert strongly_connected_components("abcde", edges) == (
        ("a", "b", "c"),
        ("d",),
        ("e",),
    )


@pytest.mark.parametrize("path", [[(50, -10), (50, 10)], [(25, 0), (75, 0)]])
def test_aligned_route_avoids_crossing_or_overlapping_an_existing_path(path):
    occupancy = _RouteOccupancy()
    occupancy.add(path)
    route = _find_orthogonal_route((0, 0), (100, 0), [], occupancy)

    assert route[0] == (0, 0)
    assert route[-1] == (100, 0)
    assert all(occupancy.penalty(a, b) == 0 for a, b in zip(route, route[1:]))


def test_aligned_route_still_respects_obstacles():
    obstacle = _Rectangle(40, -10, 60, 10)
    route = _find_orthogonal_route((0, 0), (100, 0), [obstacle], _RouteOccupancy())

    assert any(abs(y) >= 10 for x, y in route)
    with pytest.raises(RuntimeError, match="outside node bounds"):
        _find_orthogonal_route((50, 0), (50, 0), [obstacle], _RouteOccupancy())
