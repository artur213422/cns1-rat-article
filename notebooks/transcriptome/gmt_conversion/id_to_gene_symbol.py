from pathlib import Path
import polars as pl
import requests

from protocols.paths import ROOT

def read_data():
    file = Path(ROOT / "data" / "transcriptome_data" / "pathways" / "MSigDB_gene_sets" / "rnorvegicus_geneontology_Biological_Process_noRedundant_entrezgene.gmt")

    df = pl.read_csv(file, separator="\t", has_header=False, truncate_ragged_lines=True,)

    df_new = (
        df
        .with_columns(
            pl.concat_list(df.columns[2:])
              .list.drop_nulls()
              .alias("genes")
        )
        .select([
            df.columns[0],
            df.columns[1],
            "genes"
        ])
        .rename({
            df.columns[0]: "term",
            df.columns[1]: "url",
        })
    )

    print(df_new.head())
    return df_new

def convert_genes():
    df = read_data()

    out_file = (
        ROOT
        / "data"
        / "transcriptome_data"
        / "pathways"
        / "MSigDB_gene_sets"
        / "cleaned.gmt"
    )

    with open(out_file, "w", encoding="utf-8") as f:
        for row in df.iter_rows(named=True):
            ints = row["genes"]
            strings = [str(x) for x in ints]

            symbols = fetch_gene_symbols(strings)

            # GMT line: term + genes separated by TAB
            line = "\t".join([row["term"], *symbols])
            f.write(line + "\n")

    print(f"Saved to: {out_file}")


def fetch_gene_symbols(entrez_ids):
    """Convert Entrez Gene IDs to gene symbols using MyGene.info API."""
    url = "https://mygene.info/v3/gene"
    symbols = []

    batch_size = 1000  # MyGene allows batch queries
    for i in range(0, len(entrez_ids), batch_size):
        batch = entrez_ids[i:i + batch_size]
        ids_str = ",".join(batch)
        params = {"ids": ids_str, "fields": "symbol", "species": "rat"}
        response = requests.post(url, params=params)
        response.raise_for_status()
        results = response.json()

        for res in results:
            if isinstance(res, dict) and "symbol" in res:
                symbols.append(res["symbol"])
            elif isinstance(res, dict) and "notfound" in res:
                print(f"⚠️ Entrez ID not found: {res.get('query')}")
    return symbols

convert_genes()