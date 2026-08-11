from pathlib import Path

import requests

from protocols.paths import ROOT


def fetch_go_name(go_id):
    """Fetch GO term name from QuickGO API."""
    url = f"https://www.ebi.ac.uk/QuickGO/services/ontology/go/terms/{go_id}"
    response = requests.get(url, headers={"Accept": "application/json"})
    if response.status_code == 200:
        data = response.json()
        return data["results"][0]["name"]
    else:
        print("Error fetching GO term name")
    return go_id  # fallback to GO ID if name not found


def convert_gmt(input_file, output_file):
    print("Starting to convert GMT file")
    with open(input_file, "r") as infile, open(output_file, "w") as outfile:
        for line in infile:
            parts = line.strip().split("\t")
            if len(parts) < 3:
                print("Skipping malformed line in input file")
                continue
            pathway_id  = parts[0]

            # Fetch pathway name
            pathway_name = fetch_go_name(pathway_id)

            new_parts = [pathway_name] + parts[0:]

            outfile.write("\t".join(new_parts) + "\n")

    print(f"✅ Converted {input_file} → {output_file}")


input_file = Path(ROOT / "data" / "transcriptome_data" / "pathways" / "MSigDB_gene_sets" / "cleaned.gmt")
output_file = Path(ROOT / "data" / "transcriptome_data" / "pathways" / "MSigDB_gene_sets" / "cleaned_more.gmt")
convert_gmt(input_file, output_file)