"""List discrepancies for fixed high-scoring readings after running replay.py."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SELECTED = ("V ", "Z ", "AD ", "AG ", "AH ", "AI ", "AJ ", "AK ", "AL ", "AM ", "AN ", "AO ", "AR ", "AS ", "AT ", "AU ", "AV ", "AW ", "AZ ",
            "BA ", "BB ", "BC ", "BD ", "BE ", "BF ", "BG ")

if __name__ == "__main__":
    details = json.loads((HERE / "replay_details.json").read_text())
    for name, result in details.items():
        if not name.startswith(SELECTED):
            continue
        print(name)
        print("Conditional entry mismatches (trade index, oracle, candidate):")
        for entry in result["entry"]:
            if entry[1] != entry[2]:
                print(" ", entry)
        print("Conditional exit mismatches (trade index, oracle, candidate):")
        for exit_ in result["exit"]:
            if exit_[1] != exit_[2]:
                print(" ", exit_)
        print("Free run, oracle-only and candidate-only counts:",
              len(result["free"]["missing"]), len(result["free"]["extra"]))
        print()
