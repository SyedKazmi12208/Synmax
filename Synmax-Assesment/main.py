from src.csv_loader import load_apis
from src.scraper import fetch_all_apis
from src.parser import parse_well_data
from src.database import create_table, insert_data, get_existing_apis


def main():
    api_list = load_apis("apis_pythondev_test.csv")
    print(f"Loaded {len(api_list)} APIs total")

    create_table()

    existing = get_existing_apis()
    remaining = [api for api in api_list if api not in existing]

    if existing:
        print(f"Already processed: {len(existing)} — skipping")
    print(f"Remaining to fetch: {len(remaining)}\n")

    if not remaining:
        print("All APIs already in database. Nothing to do.")
        return

    success = 0
    failed = 0

    for i, api in enumerate(remaining, start=1):
        print(f"[{i}/{len(remaining)}] Processing API {api}...")

        
        html_map = fetch_all_apis([api])
        html = html_map.get(api, "")

        if not html:
            print(f"  [SKIP] {api} — no HTML returned\n")
            failed += 1
            continue

        row = parse_well_data(html, api)
        insert_data(row)
        success += 1

        print(f"  [SAVED] {api}")
        print(f"    Operator:   {row.get('Operator') or '(empty)'}")
        print(f"    Status:     {row.get('Status') or '(empty)'}")
        print(f"    Well Type:  {row.get('Well_Type') or '(empty)'}")
        print(f"    Location:   {row.get('Surface_Location') or '(empty)'}")
        print(f"    Lat/Long:   {row.get('Latitude') or '?'}, {row.get('Longitude') or '?'}")
        print(f"    Spud Date:  {row.get('Spud_Date') or '(empty)'}")
        print(f"    TVD:        {row.get('TVD') or '(empty)'}")
        print()

    total_in_db = len(existing) + success

    print("=" * 50)
    print(f"Done. {success} saved, {failed} skipped, {len(existing)} already existed.")
    print(f"Total in DB: {total_in_db} / {len(api_list)}")
    print("=" * 50)


if __name__ == "__main__":
    main()