
from copy import deepcopy
from math import exp, floor
from random import Random

from models import Schedule, ScheduledFlight
from constraints import check_constraints
from cost_function import calculate_profit


# Przydzielanie pasażerów do progów cenowych
def fill_passengers(instance, flight_id, aircraft_id, time):

    flight = instance.flights[flight_id]
    remaining = instance.aircrafts[aircraft_id].capacity

    demand = (
        flight.base_demand
        * instance.time_slots[time].demand_multiplier
    )

    passengers = {}

    levels = sorted(
        instance.price_levels.values(),
        key=lambda l: l.price_multiplier,
        reverse=True
    )

    for level in levels:

        n = min(
            remaining,
            floor(demand * level.demand_fraction)
        )

        passengers[level.id] = n
        remaining -= n

    return passengers


# Generowanie rozwiązania sąsiedniego
def neighbor(instance, schedule, rng):

    candidate = deepcopy(schedule)

    # Losowanie lotu
    flight = rng.choice(list(instance.flights.values()))

    # Sprawdzenie, czy lot znajduje się w harmonogramie
    existing = next(
        (f for f in candidate.flights
         if f.flight_id == flight.id),
        None
    )

    # Losowe usunięcie lotu
    if existing is not None and rng.random() < 0.15:

        candidate.flights.remove(existing)

        return candidate

    p = instance.parameters

    # Wyznaczenie dopuszczalnych godzin odlotu
    times = [
        t for t in instance.time_slots
        if abs(t - flight.planned_departure) <= p.time_window
        and t + flight.duration in instance.time_slots
    ]

    # Wyznaczenie samolotów o odpowiedniej klasie
    aircrafts = [
        a.id for a in instance.aircrafts.values()
        if a.aircraft_class >= flight.required_class
    ]

    if not times or not aircrafts:
        return candidate

    # Losowanie godziny i samolotu
    t = rng.choice(times)
    a = rng.choice(aircrafts)

    if existing is not None:

        # Możliwość zachowania dotychczasowego samolotu
        if rng.random() < 0.5:
            a = existing.aircraft_id

        # Możliwość zachowania dotychczasowej godziny
        if rng.random() < 0.5:
            t = existing.departure_time

        candidate.flights.remove(existing)

    # Przydzielenie pasażerów
    passengers = fill_passengers(
        instance, flight.id, a, t
    )

    # Dodanie zmodyfikowanego lotu
    candidate.flights.append(
        ScheduledFlight(
            flight_id=flight.id,
            aircraft_id=a,
            departure_time=t,
            passengers=passengers
        )
    )

    return candidate


#ALGORYTM SYMULOWANEGO WYŻARZANIA
def simulated_annealing(
        instance,
        initial_schedule=None,
        T0=10000.0,
        alpha=0.995,
        Tmin=0.01,
        max_iterations=10000,
        seed=42
):

    # Sprawdzenie parametrów algorytmu
    if not (T0 > Tmin > 0 and 0 < alpha < 1 and max_iterations > 0 ):
        raise ValueError("Niepoprawne parametry SA")
    rng = Random(seed)
    # Rozwiązanie początkowe
    if initial_schedule is not None:
        current = deepcopy(initial_schedule)
    else:
        current = Schedule()
    # Sprawdzenie rozwiązania początkowego
    if check_constraints(instance, current):
        raise ValueError(
            "Niedopuszczalny harmonogram początkowy"
        )
    current_profit = calculate_profit(instance, current)
    # Najlepsze znalezione rozwiązanie
    best = deepcopy(current)
    best_profit = current_profit
    # Temperatura początkowa
    T = T0

    # Historia przebiegu algorytmu
    history = [
        (0, current_profit, best_profit, T)
    ]
    # Główna pętla algorytmu
    for i in range(1, max_iterations + 1):

        # Warunek zakończenia
        if T < Tmin:
            break

        # Generowanie sasiada
        candidate = neighbor(instance, current, rng)
        # Sprawdzenie ograniczen
        if not check_constraints(instance, candidate):
            # Obliczenie wartości funkcji celu
            profit = calculate_profit(instance, candidate)
            # Różnica wartości funkcji celu
            delta = profit - current_profit
            # Kryterium akceptacji rozwiązania
            if delta >= 0 or rng.random() <exp(delta/T):

                current = candidate
                current_profit = profit
                # Aktualizacja najlepszego rozwiązania
                if profit > best_profit:
                    best = deepcopy(current)
                    best_profit = profit

        #Obniżenie temperatury
        T = alpha * T
        #Zapis wyników iteracji
        history.append((i, current_profit, best_profit, T))

    return best, best_profit, history
