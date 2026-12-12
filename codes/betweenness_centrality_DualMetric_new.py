from heapq import heappop, heappush
from itertools import count
from networkx.algorithms.shortest_paths.weighted import _weight_function
from tqdm import tqdm

def betweenness_dual_metric(G, weight_m=None, radius=None, attribute_s=None, attribute_t=None, sources=None, targets=None):
    betweenness = dict.fromkeys(G, 0.0)
    sources = sources if sources is not None else G.nodes()
    targets = targets if targets is not None else G.nodes()
    for s in tqdm(sources, desc="Processing sources", unit="source"):
        # Get the source node attribute value
        s_attr = G.nodes[s][attribute_s] if attribute_s is not None else 1
        S, P, sigma, D_m = _single_source_dijkstra_path_basic_radius_EdgeMultiweight(G, s, weight_m, radius)
        betweenness, _ = _accumulate_attribute_subset(G, betweenness, S, P, sigma, s, D_m, s_attr, attribute_t, targets)
    return betweenness

def _single_source_dijkstra_path_basic_radius_EdgeMultiweight(G, s, weight_m, radius):
    weight_m = _weight_function(G, weight_m)
    S = []
    P = {}
    for v in G:
        P[v] = []
    sigma = dict.fromkeys(G, 0.0)  # sigma[v]=0 for v in G
    D_m = {}
    sigma[s] = 1.0
    seen = {s: 0}
    _count = count()
    Q = []  # heap of (metric distance, counter, predecessor, current node)
    heappush(Q, (0, next(_count), s, s))

    while Q:
        (dist_m, _, pred, v) = heappop(Q)
        if v in D_m:
            continue  # skip nodes already processed
        sigma[v] += sigma[pred]  # accumulate path counts
        S.append(v)
        D_m[v] = dist_m
        for w, edgedata in G[v].items():
            vw_dist_m = dist_m + weight_m(v, w, edgedata)
            # Update shortest paths of neighbor nodes
            if w not in D_m and (w not in seen or vw_dist_m < seen[w]):
                if vw_dist_m <= radius:  # radius limit
                    seen[w] = vw_dist_m
                    heappush(Q, (vw_dist_m, next(_count), v, w))
                    sigma[w] = 0.0
                    P[w] = [v]
            elif vw_dist_m == seen[w]:  # equally short path
                sigma[w] += sigma[v]
                P[w].append(v)
    return S, P, sigma, D_m

def _accumulate_attribute_subset(G, betweenness, S, P, sigma, s, D_m, s_attr, attribute_t, targets):
    delta = dict.fromkeys(S, 0.0)
    target_set = set(targets) - {s}
    while S:
        w = S.pop()
        if w in target_set:
            # Get the target attribute and compute the decay coefficient
            attr_t = G.nodes[w][attribute_t] if attribute_t is not None else 1
            dist_st = D_m[w]  # metric distance from s to w
            coeff = ((s_attr * attr_t) / dist_st + delta[w]) / sigma[w]
        else:
            coeff = delta[w] / sigma[w]
        # Back-propagate accumulated contributions
        for v in P[w]:
            delta[v] += sigma[v] * coeff
        if w != s:
            betweenness[w] += delta[w]
    return betweenness, delta