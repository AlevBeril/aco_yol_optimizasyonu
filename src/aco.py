"""Hazır optimizasyon çözücüsü kullanmadan yönlü TSP için Ant System."""
from dataclasses import dataclass
import math
import random


@dataclass(frozen=True)
class Parameters:
    ants: int = 40
    iterations: int = 150
    alpha: float = 1.0
    beta: float = 3.0
    evaporation: float = 0.4
    q: float = 100.0
    seed: int = 6


def validate_matrix(matrix):
    n = len(matrix)
    if n < 2 or any(len(row) != n for row in matrix):
        raise ValueError('Mesafe matrisi en az 2x2 ve kare olmalı.')
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            if not math.isfinite(value) or value < 0:
                raise ValueError('Mesafeler sonlu ve sıfır veya pozitif olmalı.')
            if i == j and value != 0:
                raise ValueError('Köşegen sıfır olmalı.')


def length(route, matrix):
    return sum(matrix[a][b] for a, b in zip(route, route[1:]))


def nearest_neighbor(matrix, start=0, closed=True):
    remaining = set(range(len(matrix))) - {start}
    route = [start]
    while remaining:
        nxt = min(remaining, key=lambda j: (matrix[route[-1]][j], j))
        route.append(nxt)
        remaining.remove(nxt)
    return route + [start] if closed else route


def solve(matrix, p=Parameters(), start=0, closed=True):
    validate_matrix(matrix)
    if (not isinstance(p.ants, int) or not isinstance(p.iterations, int)
            or p.ants < 1 or p.iterations < 1):
        raise ValueError('Karınca ve iterasyon sayıları pozitif tam sayı olmalı.')
    if not all(math.isfinite(x) for x in [p.alpha, p.beta, p.evaporation, p.q]):
        raise ValueError('Parametreler sonlu olmalı.')
    if p.alpha < 0 or p.beta < 0 or not 0 < p.evaporation < 1 or p.q <= 0:
        raise ValueError('α, β ≥ 0; 0 < buharlaşma < 1; Q > 0 olmalı.')
    n = len(matrix)
    if not 0 <= start < n:
        raise ValueError('Geçersiz başlangıç.')
    rng = random.Random(p.seed)
    tau = [[1.0] * n for _ in range(n)]
    best = nearest_neighbor(matrix, start, closed)
    best_distance = length(best, matrix)
    baseline = best_distance
    history = []
    for iteration in range(p.iterations):
        tours = []
        for _ in range(p.ants):
            route, remaining = [start], set(range(n)) - {start}
            while remaining:
                candidates = sorted(remaining)
                # Log uzayı büyük α/β değerlerinde taşmayı önler.
                logs = [p.alpha * math.log(max(tau[route[-1]][j], 1e-12))
                        - p.beta * math.log(max(matrix[route[-1]][j], 1e-9)) for j in candidates]
                largest = max(logs)
                weights = [math.exp(value - largest) for value in logs]
                nxt = rng.choices(candidates, weights=weights, k=1)[0]
                route.append(nxt)
                remaining.remove(nxt)
            if closed:
                route.append(start)
            distance = length(route, matrix)
            tours.append((route, distance))
            if distance < best_distance:
                best, best_distance = route[:], distance
        # Tek yön ve trafik düzeni nedeniyle ters kenara otomatik feromon eklenmez.
        tau = [[max(1e-12, value * (1 - p.evaporation)) for value in row] for row in tau]
        for route, distance in tours:
            for a, b in zip(route, route[1:]):
                tau[a][b] += p.q / max(distance, 1e-9)
        history.append({'iteration': iteration + 1, 'best_km': best_distance,
                        'iteration_best_km': min(d for _, d in tours)})
    return {'route': best, 'distance_km': best_distance, 'history': history,
            'baseline_km': baseline}
