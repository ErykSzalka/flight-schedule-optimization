#ograniczenia
from models import ProblemInstance, Schedule
from collections import defaultdict
from math import floor




def check_constraints(instance: ProblemInstance, schedule: Schedule) -> list[str]:
    """
    Sprawdza ograniczenia harmonogramu.
    Zwraca listę naruszonych ograniczeń.
    Pusta lista oznacza poprawne rozwiązanie.
    """

    errors = []

    p = instance.parameters

    # Liczba wystąpień poszczególnych lotów
    flight_counts = defaultdict(int)

    # Loty przypisane do poszczególnych samolotów
    aircraft_schedules = defaultdict(list)

    # Liczba operacji na lotniskach w poszczególnych chwilach
    airport_operations = defaultdict(int)

    for scheduled in schedule.flights:

        # Sprawdzenie istnienia lotu i samolotu
        if scheduled.flight_id not in instance.flights:
            errors.append(
                f"Nieznany lot: {scheduled.flight_id}"
            )
            continue

        if scheduled.aircraft_id not in instance.aircrafts:
            errors.append(
                f"Nieznany samolot: {scheduled.aircraft_id}"
            )
            continue

        flight = instance.flights[scheduled.flight_id]
        aircraft = instance.aircrafts[scheduled.aircraft_id]

        flight_counts[flight.id] += 1
        aircraft_schedules[aircraft.id].append(scheduled)

        t = scheduled.departure_time
        arrival = t + flight.duration

        # 1. Okno czasowe
        if abs(t - flight.planned_departure) > p.time_window:
            errors.append(
                f"Lot {flight.id}: start poza dopuszczalnym oknem."
            )

        # 2. Krok czasowy
        if t % p.time_step != 0:
            errors.append(
                f"Lot {flight.id}: start niezgodny z krokiem czasu."
            )

        # 3. Horyzont planowania
        if t < 0 or arrival > p.time_horizon:
            errors.append(
                f"Lot {flight.id}: poza horyzontem planowania."
            )

        # 4. Klasa zasięgu
        if aircraft.aircraft_class < flight.required_class:
            errors.append(
                f"Lot {flight.id}: samolot {aircraft.id} "
                f"ma niewystarczającą klasę zasięgu."
            )

        # 5. Sloty i przepustowość lotnisk
        if t in instance.time_slots:
            airport_operations[
                (flight.departure_airport, t)
            ] += 1
        else:
            errors.append(
                f"Lot {flight.id}: brak slotu dla startu w czasie {t}."
            )

        if arrival in instance.time_slots:
            airport_operations[
                (flight.arrival_airport, arrival)
            ] += 1
        else:
            errors.append(
                f"Lot {flight.id}: brak slotu dla lądowania w czasie {arrival}."
            )

        # 6. Pasażerowie
        if any(n < 0 for n in scheduled.passengers.values()):
            errors.append(
                f"Lot {flight.id}: ujemna liczba pasażerów."
            )

        total_passengers = scheduled.total_passengers

        if total_passengers > aircraft.capacity:
            errors.append(
                f"Lot {flight.id}: przekroczona pojemność samolotu."
            )

        # 7. Ograniczenia popytu w progach cenowych
        if t in instance.time_slots:
            demand = (
                flight.base_demand
                * instance.time_slots[t].demand_multiplier
            )

            for level_id, number in scheduled.passengers.items():

                if level_id not in instance.price_levels:
                    errors.append(
                        f"Lot {flight.id}: nieznany próg cenowy {level_id}."
                    )
                    continue

                level = instance.price_levels[level_id]

                max_demand = floor(
                    demand * level.demand_fraction
                )

                if number > max_demand:
                    errors.append(
                        f"Lot {flight.id}: przekroczony popyt "
                        f"w progu cenowym {level_id}."
                    )

    # 8. Każdy lot maksymalnie raz
    for flight_id, count in flight_counts.items():
        if count > 1:
            errors.append(
                f"Lot {flight_id} występuje w harmonogramie więcej niż raz."
            )

    # 9. Ciągłość trasy i dostępność samolotów
    for aircraft_id, flights in aircraft_schedules.items():

        aircraft = instance.aircrafts[aircraft_id]

        flights.sort(key=lambda f: f.departure_time)

        current_airport = aircraft.initial_airport
        previous_arrival = None

        for scheduled in flights:

            flight = instance.flights[scheduled.flight_id]

            if flight.departure_airport != current_airport:
                errors.append(
                    f"Samolot {aircraft_id}: nieciągłość trasy "
                    f"przed lotem {flight.id}."
                )

            if (
                previous_arrival is not None
                and scheduled.departure_time < previous_arrival + p.turnaround_time
            ):
                errors.append(
                    f"Samolot {aircraft_id}: nakładające się loty."
                    f"niewystarczający czas obsługi naziemnej."
                )

            current_airport = flight.arrival_airport
            previous_arrival = (
                scheduled.departure_time + flight.duration
            )

    # 10. Przepustowość lotnisk
    for (airport_id, time), operations in airport_operations.items():

        if airport_id not in instance.airports:
            errors.append(
                f"Nieznane lotnisko: {airport_id}."
            )
            continue

        capacity = instance.airports[airport_id].capacity

        if operations > capacity:
            errors.append(
                f"Lotnisko {airport_id}: przekroczona przepustowość "
                f"w czasie {time}."
            )

    return errors
