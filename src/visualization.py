"""Wizualizacja danych wejściowych i poprawnego harmonogramu lotów."""
from collections import defaultdict

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import Patch

from models import ProblemInstance, Schedule


def format_time(value, position=None):
    """Zamienia minuty od północy na godziny i minuty."""
    minutes = int(value)
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def plot_schedule(instance: ProblemInstance, schedule: Schedule):
    fig, ax = plt.subplots(figsize=(12, 5))
    aircraft_ids = sorted(instance.aircrafts)
    positions = {aircraft_id: i for i, aircraft_id in enumerate(aircraft_ids)}
    turnaround = instance.parameters.turnaround_time

    for scheduled in schedule.flights:
        flight = instance.flights[scheduled.flight_id]
        start = scheduled.departure_time
        arrival = start + flight.duration
        y = positions[scheduled.aircraft_id]

        ax.barh(y, flight.duration, left=start, height=0.45,
                color='steelblue')
        ax.text(start + flight.duration / 2, y,
                f'{flight.departure_airport}–{flight.arrival_airport}',
                ha='center', va='center', color='white', fontsize=9)

        # Minimalny czas obsługi po lądowaniu, także po ostatnim locie.
        ground = max(0, min(turnaround, instance.parameters.time_horizon - arrival))
        if ground:
            ax.barh(y, ground, left=arrival, height=0.45,
                    color='orange', alpha=0.85)

    ax.set_yticks(range(len(aircraft_ids)),
                  [f'Samolot {i}' for i in aircraft_ids])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(FuncFormatter(format_time))
    if schedule.flights:
        start = min(s.departure_time for s in schedule.flights)
        end = max(s.departure_time + instance.flights[s.flight_id].duration
                  + turnaround for s in schedule.flights)
        ax.set_xlim(max(0, start - 15), min(instance.parameters.time_horizon, end + 15))
    else:
        ax.set_xlim(0, instance.parameters.time_horizon)
    ax.set_xlabel('Godzina')
    ax.set_title('Harmonogram lotów – wykres Gantta')
    ax.legend(handles=[Patch(color='steelblue', label='Lot'),
                       Patch(color='orange', label='Minimalna obsługa naziemna')])
    ax.set_axisbelow(True)
    ax.grid(axis='x', alpha=0.25)
    fig.tight_layout()
    return fig


def plot_slot_costs(instance: ProblemInstance):
    times = sorted(instance.time_slots)
    costs = [instance.time_slots[t].slot_cost for t in times]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.step(times, costs, where='post', color='steelblue', label='Koszt slotu')
    ax.set_xlim(0, instance.parameters.time_horizon)
    ax.xaxis.set_major_formatter(FuncFormatter(format_time))
    ax.set_xlabel('Godzina')
    ax.set_ylabel('Koszt jednej operacji [zł]')
    ax.set_title('Koszty slotów w ciągu doby')
    ax.grid(alpha=0.25)
    fig.tight_layout()
    return fig


def plot_demand(instance: ProblemInstance):
    times = sorted(instance.time_slots)
    demand = [instance.time_slots[t].demand_multiplier for t in times]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.step(times, demand, where='post', color='seagreen')
    ax.axhline(1, color='gray', linestyle='--', label='Popyt bazowy')
    ax.set_xlim(0, instance.parameters.time_horizon)
    ax.xaxis.set_major_formatter(FuncFormatter(format_time))
    ax.set_xlabel('Godzina')
    ax.set_ylabel('Mnożnik popytu')
    ax.set_title('Zmiana popytu w ciągu doby')
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    return fig


def plot_occupancy(instance: ProblemInstance, schedule: Schedule):
    fig, ax = plt.subplots(figsize=(10, 4))
    labels, occupancy = [], []

    for scheduled in schedule.flights:
        aircraft = instance.aircrafts[scheduled.aircraft_id]
        labels.append(f"Lot {scheduled.flight_id}")

        percentage = scheduled.total_passengers / aircraft.capacity * 100
        occupancy.append(percentage)

    ax.bar(labels, occupancy, color="steelblue")
    ax.axhline(100, color="red", linestyle="--")
    ax.set_ylabel("Wypełnienie [%]")
    ax.set_title("Wypełnienie samolotów")
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    return fig
def plot_all(instance: ProblemInstance, schedule: Schedule):
    plot_schedule(instance, schedule)
    plot_slot_costs(instance)
    plot_demand(instance)
    plot_occupancy(instance, schedule)

    plt.show()