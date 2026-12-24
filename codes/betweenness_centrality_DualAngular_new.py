from heapq import heappop, heappush
from itertools import count
from networkx.algorithms.shortest_paths.weighted import _weight_function
import time
from tqdm import tqdm

def betweenness_dual_angular(G, weight_m=None, weight_a=None, radius=None, attribute_s=None, attribute_t=None, sources=None, targets=None):
    betweenness = dict.fromkeys(G, 0.0)
    sources = sources if sources is not None else G.nodes()
    targets = targets if targets is not None else G.nodes()
    for s in tqdm(sources, desc="Processing sources", unit="source"):
        # Get the source node attribute value
        s_attr = G.nodes[s][attribute_s] if attribute_s is not None else 1
        S, P, sigma, _, D_m = _single_source_dijkstra_path_basic_radius_EdgeMultiweight(G, s, weight_m, weight_a, radius)
        betweenness, _ = _accumulate_attribute_subset(G, betweenness, S, P, sigma, s, D_m, s_attr, attribute_t, targets)
    return betweenness

def _single_source_dijkstra_path_basic_radius_EdgeMultiweight(G, s, weight_m, weight_a, radius):
    weight_m = _weight_function(G, weight_m)
    weight_a = _weight_function(G, weight_a)
    S = []
    P = {}
    for v in G:
        P[v] = []
    sigma = dict.fromkeys(G, 0.0) # sigma[v]=0 for v in G
    D_m = {}
    D_a = {}
    sigma[s] = 1.0
    seen = {s: 0}
    _count = count() 
    Q = [] # use Q as heap with (distance,node id) tuples
    heappush(Q, (0, 0, next(_count), s, s)) # (angular distance to source, metric distance to source, unique identifiers for nodes, pred, source)

    while Q:
        (dist_a, dist_m, _, pred, v) = heappop(Q)
        if v in D_a:
            continue # already searched this node.
        sigma[v] += sigma[pred] # count path
        S.append(v)
        D_m[v] = dist_m
        D_a[v] = dist_a
        for w, edgedata in G[v].items():
            vw_dist_m = dist_m + weight_m(v, w, edgedata)
            vw_dist_a = dist_a + weight_a(v, w, edgedata)
            if w not in D_a and (w not in seen or vw_dist_a < seen[w]):
                if vw_dist_m <= radius: # add radius
                    seen[w] = vw_dist_a
                    heappush(Q, (vw_dist_a, vw_dist_m, next(_count), v, w))
                    sigma[w] = 0.0
                    P[w] = [v] # the situation of more than one shortest predecessor
            elif w not in D_a and vw_dist_a == seen[w]:  # equally short path
                sigma[w] += sigma[v]
                P[w].append(v)

    return S, P, sigma, D_a, D_m

def _accumulate_attribute_subset(G, betweenness, S, P, sigma, s, D_m, s_attr, attribute_t, targets):
    delta = dict.fromkeys(S, 0.0)
    target_set = set(targets) - {s}
    while S:
        w = S.pop()
        if w in target_set:
            attr_t = G.nodes[w][attribute_t] if attribute_t is not None else 1
            # attribute_v = G.nodes[v][attribute_s] if attribute_s is not None else 1
            dist_st = D_m[w]  # metric distance from s to t
            coeff = ((attr_t * s_attr) / dist_st + delta[w]) / sigma[w]
        else:
            coeff = delta[w] / sigma[w]
        for v in P[w]:
            delta[v] += sigma[v] * coeff
        if w != s:
            betweenness[w] += delta[w]
    return betweenness, delta
