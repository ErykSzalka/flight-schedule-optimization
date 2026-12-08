
from data import build_instance, good_schedule
from constraints import check_constraints
from cost_function import calculate_profit
from algorithm import simulated_annealing
from visualization import plot_all, format_time

import matplotlib.pyplot as plt
import csv


def main():

    # Wczytanie danych wejściowych
    instance = build_instance()

    # Harmonogram początkowy
    initial = good_schedule()

    # Zysk przed optymalizacją
    before = calculate_profit(instance, initial)

    # Uruchomienie symulowanego wyżarzania
    best, profit, history = simulated_annealing(
        instance,
        initial_schedule=initial,
        T0=100000,
        alpha=0.9998,
        Tmin=0.01,
        max_iterations=100000,
        seed=42
    )
    # Wyświetlenie wyników
    print("--- SYMULOWANE WYŻARZANIE ---")

    print(f"Zysk początkowy: {before:.2f} zł")
    print(f"Najlepszy zysk: {profit:.2f} zł")
    print(f"Iteracje: {len(history) - 1}")
    # Sprawdzenie ograniczeń
    print("Naruszenia:", check_constraints(instance, best))

    print("\n--- HARMONOGRAM PO OPTYMALIZACJI ---")

    for s in sorted(
        best.flights,
        key=lambda s: s.departure_time
    ):

        f = instance.flights[s.flight_id]

        departure = format_time(s.departure_time)

        arrival = format_time(
            s.departure_time + f.duration
        )

        print(
            f"Lot {f.id}: "
            f"{f.departure_airport}-{f.arrival_airport}, "
            f"samolot {s.aircraft_id}, "
            f"{departure}-{arrival}, "
            f"pasażerowie: {s.total_passengers}"
        )
    # Zapis historii algorytmu do CSV
    with open("history.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "iteration",
            "current_profit",
            "best_profit",
            "temperature"
        ])

        writer.writerows(history)
    # Wykres przebiegu algorytmu
    fig, ax = plt.subplots(figsize=(12, 6))

    iterations = [h[0] for h in history]
    current_profit = [h[1] for h in history]
    best_profit = [h[2] for h in history]

    # Najlepszy zysk
    ax.plot(
        iterations,
        best_profit,
        color="red",
        linestyle="--",
        linewidth=2,
        label="Najlepszy zysk",
        zorder=2
    )

    # Bieżący zysk
    ax.plot(
        iterations,
        current_profit,
        color="blue",
        linewidth=1,
        alpha=0.8,
        label="Bieżący zysk",
        zorder=3
    )

    ax.set_xlabel("Iteracja")
    ax.set_ylabel("Zysk [zł]")
    ax.set_title("Przebieg symulowanego wyżarzania")

    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.tight_layout()
    fig.savefig("wykres_algorytmu.png", dpi=300)
    plot_all(instance, best)


if __name__ == "__main__":
    main()
