# RBA3/4 — resumable pipeline. Run with the rba3-py env:
#   /data/conda/envs/rba3-py/bin/snakemake -c 8 <target>
# Targets: seed_check, test, audit, pilot, figures, all  (more are added as stages are implemented)
import os
configfile: "config/primary.yaml"
PY = "/data/conda/envs/rba3-py/bin/python -I"
RR = "scripts/rr"
SEED = "seed/rba-experiments3_CCI_Integrated_ClaudeCode.md"
RUNS = config["data_root"] + "/runs"
ZA3 = config["data_root"] + "/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647/example_data/ST_A3_GSM4797918/data/processed"
DBD = config["data_root"] + "/processed/db"

PILOT = {
    "pilotA3_cc_native_triMean": ("cellchat", "cellchat_native", "triMean"),
    "pilotA3_cc_native_mean": ("cellchat", "cellchat_native", "mean"),
    "pilotA3_cc_common_triMean": ("cellchat", DBD + "/common_mono_cc_scsr.tsv", "triMean"),
    "pilotA3_cc_common_mean": ("cellchat", DBD + "/common_mono_cc_scsr.tsv", "mean"),
    "pilotA3_cc_scsrdb_triMean": ("cellchat", DBD + "/scsr_v1.tsv", "triMean"),
    "pilotA3_scsr_native": ("scsr", "scsr_native", None),
    "pilotA3_scsr_ccmono": ("scsr", DBD + "/cellchat_v1_mono.tsv", None),
    "pilotA3_scsr_common": ("scsr", DBD + "/common_mono_cc_scsr.tsv", None),
}

rule all:
    input: "logs/seed_check.ok", "logs/test.ok", "results/tables/r185_tableS2_rows.tsv",
           "results/tables/cellcall_tableS3_reagg.tsv", "results/tables/liu2022_A3_des_reagg.tsv",
           "results/tables/pilot_db_feature.tsv"

rule seed_check:
    input: SEED
    output: touch("logs/seed_check.ok")
    shell: "python3 scripts/seed_check.py {input} | grep -q '^21 194 433$'"

rule test:
    input: "tests/test_metrics.py", "scripts/rba3/metrics.py"
    output: touch("logs/test.ok")
    shell: "{PY} -m pytest -q tests/"

rule audit:
    input: "results/tables/r185_tableS2_rows.tsv", "results/tables/cellcall_tableS3_reagg.tsv",
           "results/tables/liu2022_A3_des_reagg.tsv"

rule r185:
    input: "results/tables/source/scsr2020_tableS2.tsv"
    output: "results/tables/r185_tableS2_rows.tsv", "results/tables/r185_db_overlap.tsv"
    shell: "{PY} scripts/r185_membership.py"

rule cellcall_s3:
    input: "results/tables/source/cellcall2021_tableS3.tsv"
    output: "results/tables/cellcall_tableS3_reagg.tsv"
    shell: "{PY} scripts/cellcall_tableS3.py"

rule liu_reagg:
    output: "results/tables/liu2022_A3_des_reagg.tsv"
    shell: "{PY} scripts/liu2022_reagg.py"

rule pilot_dbs:
    output: DBD + "/common_mono_cc_scsr.tsv", DBD + "/scsr_v1.tsv", DBD + "/cellchat_v1_mono.tsv"
    shell: "{PY} scripts/build_pilot_dbs.py"

rule pilot_run:
    input: DBD + "/common_mono_cc_scsr.tsv"
    output: RUNS + "/{rid}/DONE"
    threads: 1
    run:
        tool, db, typ = PILOT[wildcards.rid]
        out = f"{RUNS}/{wildcards.rid}"
        if tool == "cellchat":
            shell(f"{RR} scripts/pilot/run_cellchat.R --norm {ZA3}/sc_norm.tsv --meta {ZA3}/sc_meta.tsv --db {db} --type {typ} --out {out} > {out}/log.txt 2>&1")
        else:
            shell(f"{RR} scripts/pilot/run_scsr.R --norm {ZA3}/sc_norm.tsv --meta {ZA3}/sc_meta.tsv --db {db} --out {out} > {out}/log.txt 2>&1")

rule pilot:
    input: expand(RUNS + "/{rid}/DONE", rid=PILOT)
    output: "results/tables/pilot_runs.tsv", "results/tables/pilot_db_cross.tsv", "results/tables/pilot_db_feature.tsv"
    shell: "{PY} scripts/pilot/pilot_eval.py"
