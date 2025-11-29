# src/simulator_cli.py
from time import sleep
from .simulator import Simulator


def main():
    sim = Simulator(num_doctors=2, num_beds=4)

    # Seed some patients
    sim.seed_patients(n=5)

    for step in range(10):
        print("=" * 40)
        print(f"Tick #{step}, time = {sim.current_time} minutes")
        sim.tick(minutes=1)

        print("Queue:")
        for p in sim.get_queue_snapshot():
            print(
                f"  ID={p['id']} | {p['name']} | sev={p['severity']} | prio={p['priority']} | status={p['status']}"
            )

        print("\nResources:")
        res = sim.get_resources_snapshot()
        for d in res["doctors"]:
            print(f"  Doctor {d['id']} busy={d['busy']} pid={d['current_patient_id']}")
        for b in res["beds"]:
            print(f"  Bed {b['id']} occupied={b['occupied']} pid={b['current_patient_id']}")

        print("\nMetrics:", res["metrics"])
        # Just to slow down for human eyes while testing (optional)
        # sleep(0.5)


if __name__ == "__main__":
    main()
