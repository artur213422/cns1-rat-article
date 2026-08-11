from pathlib import Path

from gseapy import prerank
import pandas as pd
import polars as pl

from protocols.paths import ROOT


# Build dict: { pathway_name: [gene list] }
def gmt_to_gene_sets_dict(gmt_file: Path):
    """
    Read a .gmt file and return a dict: { pathway_name: [gene list in UPPERCASE] }
    """
    gene_sets_dict = {}
    with gmt_file.open("r") as f:
        counter_skip = 0
        counter_include = 0
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) < 3:
                continue  # skip incomplete lines

            pathway_name = parts[0]  # e.g., "Transition Metal Ion Transport (GO:0000041)"
            genes = [gene.upper() for gene in parts[2:]]  # convert genes to uppercase
            if len(genes) < 15:
                counter_skip += 1
            else:
                counter_include += 1
            gene_sets_dict[pathway_name] = genes
        print(f'Skipped {counter_skip} pathways')
        print(f'Included {counter_include} pathways')
    return gene_sets_dict

def run_gsea(gmt_file: Path, rnk_file: Path):
    rnk = pd.read_csv(rnk_file, sep="\t")

    rnk["gene"] = rnk["gene"].str.upper()
    rnk["gene"] = rnk["gene"].str.strip()

    # Load .gmt and convert gene names
    gene_sets_dict = gmt_to_gene_sets_dict(gmt_file)

    results = prerank(
        rnk=rnk,
        gene_sets=gene_sets_dict,
        outdir=None,
        min_size=15,
        max_size=500,
        permutation_num=1000
    )

    print(results.res2d.head())

    return results

def run_gsea_and_save_excel(gmt_file: Path, rnk_file: Path):
    results = run_gsea(gmt_file, rnk_file)
    results.res2d.to_excel("gsea_analysed.xlsx")

def run_gsea_and_save_csv(gmt_file: Path):
    rnk_file = Path(ROOT / "data" / "transcriptome_data" / "src" / "rnk.csv")
    output_dir = gmt_file.parent

    results = run_gsea(gmt_file, rnk_file)
    output_file = output_dir / "gsea_analysed.csv"
    results.res2d.to_csv(output_file, index=False)


path = Path(ROOT / "data" / "transcriptome_data" / "pathways" / "MSigDB_gene_sets" / "cleaned.gmt")
run_gsea_and_save_csv(path)
print("Done")