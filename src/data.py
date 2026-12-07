#dane wejsciowe 
from models import (Aircraft, Flight, Airport, TimeSlot, PriceLevel,
                    ProblemInstance, ScheduledFlight, Schedule)
from config import PARAMETERS


def build_instance() -> ProblemInstance:
    aircrafts = {
        1: Aircraft(id=1, capacity=100, aircraft_class=2,
                    operating_cost=2.0, initial_airport="KRK"),
        2: Aircraft(id=2, capacity=60, aircraft_class=1,
                    operating_cost=1.0, initial_airport="WAW"),
    }

    flights = {
        1: Flight(id=1, departure_airport="KRK", arrival_airport="WAW",
                  duration=60, required_class=1, planned_departure=480,
                  base_demand=90, base_price=300.0),
        2: Flight(id=2, departure_airport="WAW", arrival_airport="KRK",
                  duration=60, required_class=1, planned_departure=600,
                  base_demand=80, base_price=300.0),
        3: Flight(id=3, departure_airport="WAW", arrival_airport="GDN",
                  duration=45, required_class=1, planned_departure=500,
                  base_demand=50, base_price=200.0),
    }

    airports = {
        "KRK": Airport(id="KRK", capacity=2),
        "WAW": Airport(id="WAW", capacity=2),
        "GDN": Airport(id="GDN", capacity=2),
    }

    time_slots = {}
    for t in range(0, PARAMETERS.time_horizon + 1, PARAMETERS.time_step):
        peak = 420 <= t <= 540 or 960 <= t <= 1080
        time_slots[t] = TimeSlot(
            time=t,
            slot_cost=20.0 if peak else 10.0,
            price_multiplier=1.0,
            demand_multiplier=1.2 if peak else 1.0,
        )

    price_levels = {
        1: PriceLevel(id=1, price_multiplier=1.0, demand_fraction=0.5),
        2: PriceLevel(id=2, price_multiplier=0.8, demand_fraction=0.3),
        3: PriceLevel(id=3, price_multiplier=0.6, demand_fraction=0.2),
    }

    return ProblemInstance(aircrafts, flights, airports,
                           time_slots, price_levels, PARAMETERS)


def good_schedule() -> Schedule:
    return Schedule(flights=[
        ScheduledFlight(flight_id=1, aircraft_id=1, departure_time=480,
                        passengers={1: 50, 2: 30, 3: 20}),
        ScheduledFlight(flight_id=2, aircraft_id=1, departure_time=600,
                        passengers={1: 35, 2: 20}),
        ScheduledFlight(flight_id=3, aircraft_id=2, departure_time=500,
                        passengers={1: 25, 2: 15}),
    ])


def bad_schedule() -> Schedule:
    # samolot 2 stoi w WAW, a lot 1 startuje z KRK; start 47 nie jest
    # wielokrotnością 5 i jest daleko od 480; 100 pasażerów > pojemność 60
    return Schedule(flights=[
        ScheduledFlight(flight_id=1, aircraft_id=2, departure_time=47,
                        passengers={1: 100}),
    ])