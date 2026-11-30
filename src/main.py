from data import build_instance, good_schedule, bad_schedule
from constraints import check_constraints
from cost_function import calculate_profit


def report(name, instance, schedule, rho=0.1):
    print(f"=== {name} ===")
    errors = check_constraints(instance, schedule)
    if errors:
        print(f"Naruszenia ({len(errors)}):")
        for e in errors:
            print(" -", e)
    else:
        print("Brak naruszeń ograniczeń.")
        print(f"Zysk netto: {calculate_profit(instance, schedule, rho):.4f}")
    print()


def main():
    instance = build_instance()
    report("Poprawny harmonogram", instance, good_schedule())
    report("Niepoprawny harmonogram", instance, bad_schedule())


if __name__ == "__main__":
    main()