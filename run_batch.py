# run_batch.py
import os
import csv
import re
from statistics import mean
from typing import List, Optional

from data_builder import save_instance
from assess import assess_instance

# ---------- PODEŠAVANJE TESTA ----------
# Veličine instanci koje želiš da pokreneš (po 3 instance za svaku)
SIZES: List[int] = [20, 50, 120, 500, 1000, 10000]
SEED_BASE: int = 77  # baza za reproducibilnost (77, 78, 79)

_MS_RE = re.compile(r"([\d.]+)\s*ms")

def _ms_from(s: Optional[str]) -> Optional[float]:
    """Izvuci ms kao float iz stringa 'XXX ms / Y.YYY s'. Vrati None ako ne uspije."""
    if not s:
        return None
    m = _MS_RE.search(str(s))
    return float(m.group(1)) if m else None


def print_and_write_table(rows, size, csv_writer):
    """Ispis tabele u konzolu i upis u CSV (sa prosjecima)."""
    # Header u konzoli (isti raspored kao u slici)
    print(f"\n-----  REZULTATI (Instanca sa {size} zaposlenih)  -----")
    header = (f"{'Instanca':<9} | {'Satnica':<10} | {'Max sati':<10} | "
              f"{'PuLP trošak':<15} | {'Pohlepni Trošak':<17} | "
              f"{'Avg. PuLP (ms)':<13} | {'Avg. Pohlepni (ms)':<18}")
    print(header)
    print("-" * len(header))

    # Sekcija u CSV-u
    csv_writer.writerow([f"VELIČINA={size}"])
    csv_writer.writerow([
        "Instanca", "Satnica", "Max sati",
        "PuLP trošak", "Pohlepni Trošak",
        "Avg. PuLP (ms)", "Avg. Pohlepni (ms)"
    ])

    # Skupljanje za prosjek
    pulp_costs, greedy_costs = [], []
    pulp_ms_all, greedy_ms_all = [], []

    for r in rows:
        # Troškovi (format + agregacija)
        pulp_cost_str = f"{r['pulp_cost']:.2f}" if r['pulp_cost'] != float('inf') else r.get('pulp_cost_str', 'Nema rjesenje')
        greedy_cost_str = f"{r['greedy_cost']:.2f}" if r['greedy_cost'] != float('inf') else r.get('greedy_cost_str', 'Nema rjesenje')

        # Vrijeme u ms (samo broj; ako nema, ostavi prazno)
        pulp_ms = _ms_from(r.get('pulp_time'))
        greedy_ms = _ms_from(r.get('greedy_time'))

        # Ispis u konzolu
        print(f"{r['id']:<9} | {r['rate_range']:<10} | {r['hours_range']:<10} | "
              f"{pulp_cost_str:<15} | {greedy_cost_str:<17} | "
              f"{(f'{pulp_ms:.2f}' if pulp_ms is not None else '-'):>13} | "
              f"{(f'{greedy_ms:.2f}' if greedy_ms is not None else '-'):>18}")

        # Upis u CSV (kolone kao na slici)
        csv_writer.writerow([
            r['id'], r['rate_range'], r['hours_range'],
            pulp_cost_str, greedy_cost_str,
            f"{pulp_ms:.2f}" if pulp_ms is not None else "-",
            f"{greedy_ms:.2f}" if greedy_ms is not None else "-"
        ])

        # Agregacija za prosjeke (samo numeričke vrijednosti)
        if r['pulp_cost'] not in (None, float('inf')):
            pulp_costs.append(r['pulp_cost'])
        if r['greedy_cost'] not in (None, float('inf')):
            greedy_costs.append(r['greedy_cost'])
        if pulp_ms is not None:
            pulp_ms_all.append(pulp_ms)
        if greedy_ms is not None:
            greedy_ms_all.append(greedy_ms)

    # PROSJEK red (isti naziv kao ranije, ali po novim kolonama)
    avg_p = f"{mean(pulp_costs):.2f}" if pulp_costs else "-"
    avg_g = f"{mean(greedy_costs):.2f}" if greedy_costs else "-"
    avg_p_ms = f"{mean(pulp_ms_all):.2f}" if pulp_ms_all else "-"
    avg_g_ms = f"{mean(greedy_ms_all):.2f}" if greedy_ms_all else "-"

    print("-" * len(header))
    print(f"{'PROSJEK':<9} | {'-':<10} | {'-':<10} | "
          f"{avg_p:<15} | {avg_g:<17} | {avg_p_ms:>13} | {avg_g_ms:>18}")

    csv_writer.writerow(["PROSJEK", "-", "-", avg_p, avg_g, avg_p_ms, avg_g_ms])
    csv_writer.writerow([])  # prazna linija između sekcija


def run_for_size(n_employees: int):
    """Generiše 3 instance određene veličine i ispisuje/upiše rezultate."""
    # generiši 3 instance (ID: 1,2,3) sa različitim seed-ovima
    for i in [1, 2, 3]:
        save_instance(i, n_employees, seed=SEED_BASE + i)

    # evaluiraj (assess_instance treba da vrati ključeve koje ovdje čitamo)
    rows = [assess_instance(i) for i in [1, 2, 3]]

    # upis/ispis
    with open("results.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        print_and_write_table(rows, n_employees, writer)


if __name__ == "__main__":
    # Svaki put krećemo "čisto": obriši prethodni CSV da ne duplira sekcije
    if os.path.exists("results.csv"):
        os.remove("results.csv")

    for N in SIZES:
        run_for_size(N)

    print("\n✔ Gotovo. Rezultati su upisani u 'results.csv' i prikazani iznad.")
