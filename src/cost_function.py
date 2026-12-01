#funkcja celu
from models import ProblemInstance, Schedule
def calculate_profit(instance: ProblemInstance,
                     schedule: Schedule,
                     ) -> float:
    """
    Oblicza zysk dla podanego harmonogramu.
    """
    rho = instance.parameters.rho
    revenue = 0.0
    flight_cost = 0.0
    slot_cost = 0.0

    for scheduled in schedule.flights:

        flight = instance.flights[scheduled.flight_id]
        aircraft = instance.aircrafts[scheduled.aircraft_id]

        departure = scheduled.departure_time
        arrival = departure + flight.duration

        dep_slot = instance.time_slots[departure]
        arr_slot = instance.time_slots[arrival]

        # Koszt slotów: start + lądowanie
        flight_slot_cost = dep_slot.slot_cost + arr_slot.slot_cost

        # Przychód z biletów
        for level_id, number_of_passengers in scheduled.passengers.items():

            level = instance.price_levels[level_id]

            ticket_price = level.price_multiplier * (
                flight.base_price * dep_slot.price_multiplier
                + rho * flight_slot_cost
            )

            revenue += number_of_passengers * ticket_price

        # Koszt eksploatacji samolotu
        flight_cost += aircraft.operating_cost * flight.duration

        # Opłaty slotowe
        slot_cost += flight_slot_cost

    return revenue - flight_cost - slot_cost
