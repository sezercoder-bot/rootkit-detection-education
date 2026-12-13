"""Compare fictional process snapshots using (PID, start time) identities."""

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:
    time: str
    scope: str
    source: str
    processes: frozenset


def compare(left, right):
    reasons = []
    if left.scope != right.scope:
        reasons.append("scope")
    if left.time != right.time:
        reasons.append("time")
    if left.source == right.source:
        reasons.append("source")
    left_only = left.processes - right.processes
    right_only = right.processes - left.processes
    if not reasons:
        reasons.append("difference" if left_only or right_only else "match")
    return sorted(left_only), sorted(right_only), reasons


def scenarios():
    service = (1842, "09:42:17")
    worker = (3010, "09:48:04")
    full = frozenset([service, worker])
    partial = frozenset([worker])
    return [
        Snapshot("10:00:00", "host", "B", full),
        Snapshot("10:00:00", "host", "B", partial),
        Snapshot("10:00:03", "host", "B", partial),
        Snapshot("10:00:00", "container", "B", partial),
        Snapshot("10:00:00", "host", "A", full),
        Snapshot("10:00:03", "host", "B", partial | {(1842, "10:00:02")}),
    ]


NOTES = {
    "tr": {
        "match": "Kayıtlar uyuşuyor. Bu gözlem yalnızca verilen anı kapsar.",
        "difference": "Farkı üçüncü bir kayıtla araştır. Hizmetin çıkış saatini kontrol et.",
        "scope": "Kapsamlar farklı. Aynı süreç ad alanından kayıt iste.",
        "time": "Saatler farklı. Aradaki başlama ve bitiş olaylarını kontrol et.",
        "source": "Ortak veri kaynağı. Bağımsız kayıt iste.",
        "pid": "Aynı PID, farklı başlangıç. İki süreç kimliğini ayrı izle.",
    },
    "en": {
        "match": "The records agree for the sampled instant.",
        "difference": "Investigate with a third record. Check for a service exit event.",
        "scope": "Different scopes. Request the same process namespace.",
        "time": "Different times. Check intervening start and exit events.",
        "source": "Shared source. Request independent evidence.",
        "pid": "Same PID, different start. Track the two process identities separately.",
    },
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=NOTES, default="tr")
    parser.add_argument("--case", type=int, choices=range(1, 7))
    args = parser.parse_args()
    notes = NOTES[args.lang]
    cases = scenarios()
    baseline = Snapshot("10:00:00", "host", "A", cases[0].processes)
    print("L", baseline.source, baseline.time, baseline.scope, sorted(baseline.processes))
    for number, sample in enumerate(cases, 1):
        if args.case and args.case != number:
            continue
        left, right, reasons = compare(baseline, sample)
        print(f"\n#{number} R", sample.source, sample.time, sample.scope, sorted(sample.processes))
        print("L − R", left, " R − L", right)
        for reason in reasons:
            print(notes[reason])
        if sample.scope == baseline.scope and {pid for pid, _ in left} & {pid for pid, _ in right}:
            print(notes["pid"])


if __name__ == "__main__":
    main()
