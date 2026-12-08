
from models import (
    Aircraft, Flight, Airport, TimeSlot,
    PriceLevel, ProblemInstance,
    ScheduledFlight, Schedule
)

from config import PARAMETERS
from math import floor


def build_instance() -> ProblemInstance:


    # SAMOLOTY

    aircrafts = {
        1: Aircraft(1, 180, 3, 35.0, "KRK"),
        2: Aircraft(2, 150, 2, 28.0, "WAW"),
        3: Aircraft(3, 120, 2, 23.0, "GDN"),
        4: Aircraft(4, 90, 1, 18.0, "WRO"),
        5: Aircraft(5, 70, 1, 14.0, "POZ"),
    }

    # LOTNISKA
    airports = {
        "KRK": Airport("KRK", 2),
        "WAW": Airport("WAW", 3),
        "GDN": Airport("GDN", 2),
        "WRO": Airport("WRO", 2),
        "POZ": Airport("POZ", 2),
    }

    # LOTY
    # ID, lotnisko startowe, lotnisko docelowe,czas trwania, wymagana klasa samolotu,planowany odlot, popyt bazowy, cena biletu

    flights = {

        # Loty poranne
        1: Flight(1, "KRK", "WAW", 60, 1, 360, 150, 280),
        2: Flight(2, "WAW", "GDN", 55, 1, 370, 130, 260),
        3: Flight(3, "GDN", "WRO", 70, 2, 380, 110, 320),
        4: Flight(4, "WRO", "POZ", 45, 1, 390, 80, 190),
        5: Flight(5, "POZ", "KRK", 60, 1, 400, 65, 240),

        6: Flight(6, "WAW", "KRK", 60, 1, 480, 170, 300),
        7: Flight(7, "GDN", "WAW", 55, 1, 490, 140, 280),
        8: Flight(8, "WRO", "GDN", 70, 2, 500, 120, 330),
        9: Flight(9, "POZ", "WRO", 45, 1, 510, 85, 210),
        10: Flight(10, "KRK", "POZ", 60, 1, 520, 75, 250),

        # Loty przedpołudniowe

        11: Flight(11, "KRK", "GDN", 75, 2, 600, 160, 350),
        12: Flight(12, "WAW", "WRO", 60, 2, 610, 145, 300),
        13: Flight(13, "GDN", "POZ", 55, 1, 620, 115, 270),
        14: Flight(14, "WRO", "KRK", 50, 1, 630, 95, 220),
        15: Flight(15, "POZ", "WAW", 55, 1, 640, 90, 250),
        # Loty popołudniowe
        16: Flight(16, "GDN", "KRK", 75, 2, 750, 155, 360),
        17: Flight(17, "WRO", "WAW", 60, 2, 760, 150, 310),
        18: Flight(18, "POZ", "GDN", 55, 1, 770, 120, 280),
        19: Flight(19, "KRK", "WRO", 50, 1, 780, 100, 230),
        20: Flight(20, "WAW", "POZ", 55, 1, 790, 85, 260),
        # Loty w godzinach szczytu
        21: Flight(21, "KRK", "WAW", 60, 2, 960, 200, 340),
        22: Flight(22, "WAW", "GDN", 55, 2, 970, 175, 320),
        23: Flight(23, "GDN", "WRO", 70, 2, 980, 145, 380),
        24: Flight(24, "WRO", "POZ", 45, 1, 990, 110, 250),
        25: Flight(25, "POZ", "KRK", 60, 1, 1000, 100, 290),
        # Loty wieczorne
        26: Flight(26, "WAW", "KRK", 60, 1, 1140, 140, 290),
        27: Flight(27, "GDN", "WAW", 55, 1, 1150, 125, 270),
        28: Flight(28, "WRO", "GDN", 70, 2, 1160, 100, 310),
        29: Flight(29, "POZ", "WRO", 45, 1, 1170, 75, 200),
        30: Flight(30, "KRK", "POZ", 60, 1, 1180, 60, 230),
    }

    # SLOTY CZASOWE
    time_slots = {}
    for t in range(
        0,
        PARAMETERS.time_horizon + 1,
        PARAMETERS.time_step
    ):

        # Godziny nocne: 00:00-06:00
        if t < 360:

            slot_cost = 50.0
            price_multiplier = 0.75
            demand_multiplier = 0.5

        # Szczyt poranny: 06:00-09:00
        elif 360 <= t < 540:

            slot_cost = 300.0
            price_multiplier = 1.15
            demand_multiplier = 1.2

        # Szczyt popołudniowy: 16:00-19:00
        elif 960 <= t < 1140:

            slot_cost = 350.0
            price_multiplier = 1.2
            demand_multiplier = 1.3

        # Godziny wieczorne: 21:00-24:00
        elif t >= 1260:

            slot_cost = 80.0
            price_multiplier = 0.85
            demand_multiplier = 0.7

        # Pozostałe godziny
        else:

            slot_cost = 150.0
            price_multiplier = 1.0
            demand_multiplier = 1.0

        time_slots[t] = TimeSlot(
            time=t,
            slot_cost=slot_cost,
            price_multiplier=price_multiplier,
            demand_multiplier=demand_multiplier
        )


    # PROGI CENOWE
    price_levels = {

        1: PriceLevel(
            id=1,
            price_multiplier=1.0,
            demand_fraction=0.5
        ),

        2: PriceLevel(
            id=2,
            price_multiplier=0.8,
            demand_fraction=0.3
        ),

        3: PriceLevel(
            id=3,
            price_multiplier=0.6,
            demand_fraction=0.2
        ),
    }

    return ProblemInstance(
        aircrafts,
        flights,
        airports,
        time_slots,
        price_levels,
        PARAMETERS
    )



# POPRAWNY HARMONOGRAM POCZĄTKOWY
def good_schedule() -> Schedule:

    instance = build_instance()

    schedule = Schedule()

    # Przypisanie lotów do samolotów
    assignments = {

        1: [1, 6, 11, 16, 21, 26],
        2: [2, 7, 12, 17, 22, 27],
        3: [3, 8, 13, 18, 23, 28],
        4: [4, 9, 14, 19, 24, 29],
        5: [5, 10, 15, 20, 25, 30],
    }

    for aircraft_id, flight_ids in assignments.items():

        aircraft = instance.aircrafts[aircraft_id]

        for flight_id in flight_ids:

            flight = instance.flights[flight_id]

            departure = flight.planned_departure

            slot = instance.time_slots[departure]

            demand = (
                flight.base_demand
                * slot.demand_multiplier
            )

            # Początkowo wykorzystujemy maksymalnie
            # 70% pojemności samolotu

            remaining = floor(aircraft.capacity * 0.7)

            passengers = {}

            for level in instance.price_levels.values():

                number = min(
                    remaining,
                    floor(demand * level.demand_fraction)
                )

                passengers[level.id] = number

                remaining -= number

            schedule.flights.append(
                ScheduledFlight(
                    flight_id=flight_id,
                    aircraft_id=aircraft_id,
                    departure_time=departure,
                    passengers=passengers
                )
            )

    return schedule


# NIEPOPRAWNY HARMONOGRAM TESTOWY
def bad_schedule() -> Schedule:

    return Schedule(flights=[

        ScheduledFlight(
            flight_id=1,
            aircraft_id=5,
            departure_time=47,
            passengers={1: 200}
        ),

        ScheduledFlight(
            flight_id=1,
            aircraft_id=2,
            departure_time=360,
            passengers={1: 100}
        ),

    ])
