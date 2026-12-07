from data import build_instance, good_schedule, bad_schedule
from constraints import check_constraints
from cost_function import calculate_profit
from visualization import plot_all
def report(name, instance, schedule):
    print(f"=== {name} ===")
    errors = check_constraints(instance, schedule)
    if errors:
        print(f"Naruszenia ({len(errors)}):")
        for e in errors:
            print(" -", e)
    else:
        print("Brak naruszeń ograniczeń.")
        print(f"Zysk netto: {calculate_profit(instance, schedule):.4f}")
    print()


def main():
    instance = build_instance()
    schedule = good_schedule()

    report("Poprawny harmonogram", instance, schedule)
    report("Niepoprawny harmonogram", instance, bad_schedule())

    plot_all(instance, schedule)
if __name__ == "__main__":
    main()