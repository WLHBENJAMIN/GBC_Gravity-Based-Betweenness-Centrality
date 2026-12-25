import math
import libpysal
import networkx as nx

def _length(a, b, c):
    l1 = math.sqrt((b[0] - a[0])**2 + (b[1] - a[1])**2)
    l2 = math.sqrt((c[0] - b[0])**2 + (c[1] - b[1])**2)
    return (l1 + l2) / 2

def _angle(a, b, c):
    """
    Measure the angle between a-b, b-c (in degrees). Helper for ``gdf_to_nx``.
    Adapted from cityseer's implementation.
    """
    a1 = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    a2 = math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]))
    return (abs((a2 - a1 + 180) % 360 - 180)) / 180 * math.pi

def _generate_dual(graph, gdf_network, fields, angular, metric):
    """Generate dual graph."""

    sw = libpysal.weights.Queen.from_dataframe(gdf_network, silence_warnings=True)
    cent = gdf_network.geometry.centroid
    gdf_network["temp_x_coords"] = cent.x
    gdf_network["temp_y_coords"] = cent.y

    for i, row in enumerate(gdf_network.itertuples()):
        index = row.Index
        data = list(row)[1:-2]
        attributes = dict(zip(fields, data, strict=True))
        graph.add_node(index, **attributes)

        if sw.cardinalities[i] > 0:
            for n in sw.neighbors[i]:
                start = index
                end = gdf_network.index[n]
                p0 = row.geometry.coords[0]
                p1 = row.geometry.coords[-1]
                geom = gdf_network.geometry.iloc[n]
                p2 = geom.coords[0]
                p3 = geom.coords[-1]
                points = [p0, p1, p2, p3]
                shared = [x for x in points if points.count(x) > 1]
                if shared:  # fix for non-planar graph
                    remaining = [e for e in points if e not in [shared[0]]]
                    if len(remaining) == 2:
                        angular_value = _angle(remaining[0], shared[0], remaining[1])
                        metric_value = _length(remaining[0], shared[0], remaining[1])
                        graph.add_edge(start, end, **{angular: angular_value}, **{metric: metric_value})

def gdf_to_DualGraph(gdf_network, length="st_len", angular="angular", metric="metric"):

    gdf_network = gdf_network.copy()
    net = nx.Graph()

    net.graph["crs"] = gdf_network.crs
    gdf_network[length] = gdf_network.geometry.length
    fields = list(gdf_network.columns)

    _generate_dual(net, gdf_network, fields, angular=angular, metric=metric)

    return net
