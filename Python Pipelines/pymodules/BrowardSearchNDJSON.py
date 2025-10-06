import argparse
import json
import os
import hashlib
import sys
from typing import List, Dict, Any



def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_ndjson(path: str, docs: List[Dict[str, Any]]):
    with open(path, "w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

def make_case_docs(cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    docs = []
    for j in cases:
        judge = j.get("Judge_Name")
        for c in j.get("cases", []):
            case_no = c.get("Case_Number") or ""
            ch_no = str(c.get("Charge_Number") or "0")
            key = f"{case_no}#{ch_no}" if case_no else hashlib.md5(json.dumps(c, sort_keys=True).encode()).hexdigest()
            doc = {
                "id": key,
                "case_number": case_no,
                "charge_number": ch_no,
                "judge_name": judge,
                "attorney_name": c.get("Attorney_Name"),
                "bar_number": c.get("Bar_Number"),
                "charge_type": c.get("Charge_Type"),
                "statute": c.get("Current_Offense_Statute"),
                "is_guilty": int(c.get("is_guilty",0)),
                "is_not_guilty": int(c.get("is_not_guilty",0)),
                "is_dismissed": int(c.get("is_dismissed",0)),
                "is_nolle": int(c.get("is_nolle",0)),
                "is_withheld": int(c.get("is_withheld",0)),
                "is_plea": int(c.get("is_plea",0)),
            }
            doc["content"] = (
                f"Case {doc['case_number']} (charge {doc['charge_number']}) before Judge {doc['judge_name']}. "
                f"Attorney {doc['attorney_name']} (Bar {doc['bar_number']}). "
                f"Charge: {doc['charge_type']} under statute {doc['statute']}. "
                f"Outcome flags: guilty={doc['is_guilty']}, not_guilty={doc['is_not_guilty']}, "
                f"dismissed={doc['is_dismissed']}, nolle={doc['is_nolle']}, "
                f"withheld={doc['is_withheld']}, plea={doc['is_plea']}."
            )
            docs.append(doc)
    return docs

def make_judge_offense_docs(jc: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    docs = []
    for row in jc:
        judge = row.get("Judge_Name")
        for off in row.get("offenses", []):
            key = f"{judge}::{off.get('Current_Offense_Statute') or off.get('Current_Offense_Description')}"
            doc = {
                "id": hashlib.md5(key.encode()).hexdigest(),
                "judge_name": judge,
                "offense_description": off.get("Current_Offense_Description"),
                "statute": off.get("Current_Offense_Statute"),
                "total_charges": off.get("total_charges", 0),
                "total_cases": off.get("total_cases", 0),
                "convictions": off.get("convictions", 0),
                "dismissals": off.get("dismissals", 0),
                "withhelds": off.get("withhelds", 0),
                "acquittals": off.get("acquittals", 0),
                "conviction_rate": off.get("conviction_rate", 0.0),
                "dismissal_rate": off.get("dismissal_rate", 0.0),
                "withheld_rate": off.get("withheld_rate", 0.0),
                "acquittal_rate": off.get("acquittal_rate", 0.0),
            }
            doc["content"] = (
                f"Judge {doc['judge_name']} on offense {doc['offense_description']} ({doc['statute']}). "
                f"Charges {doc['total_charges']} across {doc['total_cases']} cases: "
                f"{doc['convictions']} convictions ({doc['conviction_rate']:.2%}), "
                f"{doc['dismissals']} dismissals ({doc['dismissal_rate']:.2%}), "
                f"{doc['withhelds']} withheld ({doc['withheld_rate']:.2%}), "
                f"{doc['acquittals']} acquittals ({doc['acquittal_rate']:.2%})."
            )
            docs.append(doc)
    return docs

def make_attorney_judge_charge_docs(ajc: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    docs = []
    for row in ajc:
        judge = row.get("Judge_Name")
        for a in row.get("attorneys", []):
            att = a.get("Attorney_Name")
            bar = a.get("Bar_Number")
            for ch in a.get("charges_by_type", []):
                key = f"{judge}::{bar or att}::{ch.get('Current_Offense_Statute') or ch.get('Charge_Type')}"
                doc = {
                    "id": hashlib.md5(key.encode()).hexdigest(),
                    "judge_name": judge,
                    "attorney_name": att,
                    "bar_number": bar,
                    "charge_type": ch.get("Charge_Type"),
                    "statute": ch.get("Current_Offense_Statute"),
                    "charges": ch.get("charges", 0),
                    "guilty_rate": ch.get("guilty_rate", 0.0),
                    "not_guilty_rate": ch.get("not_guilty_rate", 0.0),
                    "dismissed_rate": ch.get("dismissed_rate", 0.0),
                    "nolle_rate": ch.get("nolle_rate", 0.0),
                    "withheld_rate": ch.get("withheld_rate", 0.0),
                    "plea_rate": ch.get("plea_rate", 0.0),
                }
                doc["content"] = (
                    f"Attorney {doc['attorney_name']} (Bar {doc['bar_number']}) before Judge {doc['judge_name']} "
                    f"on {doc['charge_type']} ({doc['statute']}). Charges={doc['charges']}. Outcomes: "
                    f"guilty_rate={doc['guilty_rate']:.2%}, not_guilty_rate={doc['not_guilty_rate']:.2%}, "
                    f"dismissed_rate={doc['dismissed_rate']:.2%}, nolle_rate={doc['nolle_rate']:.2%}, "
                    f"withheld_rate={doc['withheld_rate']:.2%}, plea_rate={doc['plea_rate']:.2%}."
                )
                docs.append(doc)
    return docs

def make_attorney_judge_docs(ajs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    docs = []
    for row in ajs:
        judge = row.get("Judge_Name")
        for a in row.get("attorneys", []):
            att = a.get("Attorney_Name")
            bar = a.get("Bar_Number")
            totals = a.get("totals", {}) or {}
            key = f"{judge}::{bar or att}"
            doc = {
                "id": hashlib.md5(key.encode()).hexdigest(),
                "judge_name": judge,
                "attorney_name": att,
                "bar_number": bar,
            }
            doc.update(totals)
            parts = [f"{k}={v}" for k, v in totals.items()]
            doc["content"] = (
                f"Attorney {att} (Bar {bar}) before Judge {judge}. " +
                ("Totals: " + ", ".join(parts) + "." if parts else "Totals: none.")
            )
            docs.append(doc)
    return docs

def main(stats: str, outDir: str, loadJSON):
    '''parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="full_case_dispositions_2024.json")
    parser.add_argument("--judge-charge", default="judge_charge_stats_2024.json")
    parser.add_argument("--attorney-judge-charge", default="attorney_judge_charge_stats_2024.json")
    parser.add_argument("--attorney-judge", default="attorney_judge_stats_2024.json")
    parser.add_argument("--outdir", default=".")
    args = parser.parse_args()'''

    if(stats == "cases"):
         case_docs = make_case_docs(loadJSON)
         os.makedirs(outDir, exist_ok=True)
         out_cases = os.path.join(outDir, "cases_index_2024.ndjson")
         write_ndjson(out_cases, case_docs)
         return None
    elif(stats == "judge-charge"):
         judge_offense_docs = make_judge_offense_docs(loadJSON)
         os.makedirs(outDir, exist_ok=True)
         out_judge_offense = os.path.join(outDir, "judge_offense_index_2024.ndjson")
         write_ndjson(out_judge_offense, judge_offense_docs)
         return None
    elif(stats == "attorney-judge-charge"):
         attorney_judge_charge_docs = make_attorney_judge_charge_docs(loadJSON)
         os.makedirs(outDir, exist_ok=True)
         out_ajc = os.path.join(outDir, "attorney_judge_charge_index_2024.ndjson")
         write_ndjson(out_ajc, attorney_judge_charge_docs)
         return None
    elif(stats == "attorney-judge"):
         attorney_judge_docs = make_attorney_judge_docs(loadJSON)
         os.makedirs(outDir, exist_ok=True)
         out_ajs = os.path.join(outDir, "attorney_judge_index_2024.ndjson")
         write_ndjson(out_ajs, attorney_judge_docs)
         return None
    else:
         print("Invalid stats type")
         return None

'''    # Load inputs
    cases = load_json(args.cases)
    jc = load_json(args.judge_charge)
    ajc = load_json(args.attorney_judge_charge)
    ajs = load_json(args.attorney_judge)

    # Build docs
    case_docs = make_case_docs(cases)
    judge_offense_docs = make_judge_offense_docs(jc)
    attorney_judge_charge_docs = make_attorney_judge_charge_docs(ajc)
    attorney_judge_docs = make_attorney_judge_docs(ajs)

    # Outputs
    os.makedirs(args.outdir, exist_ok=True)
    out_cases = os.path.join(args.outdir, "cases_index_2024.ndjson")
    out_judge_offense = os.path.join(args.outdir, "judge_offense_index_2024.ndjson")
    out_ajc = os.path.join(args.outdir, "attorney_judge_charge_index_2024.ndjson")
    out_ajs = os.path.join(args.outdir, "attorney_judge_index_2024.ndjson")

    write_ndjson(out_cases, case_docs)
    write_ndjson(out_judge_offense, judge_offense_docs)
    write_ndjson(out_ajc, attorney_judge_charge_docs)
    write_ndjson(out_ajs, attorney_judge_docs)

    print("Wrote:")
    print("  ", out_cases)
    print("  ", out_judge_offense)
    print("  ", out_ajc)
    print("  ", out_ajs)

if __name__ == "__main__":
    main()'''
