# Dataset scale and pediatric wrist fracture subtype classification

Code, class mapping, patient-level partitions, draw and fold manifests and expert consensus labels accompanying the
article "The Effect of Dataset Scale on Multi-Class Pediatric Wrist Fracture Classification: A Scale-Matched Replication
Study".

The study uses the public GRAZPEDWRI-DX collection. **No radiographs are included in this repository.** Download the
images and `dataset.csv` from the original source (figshare, doi:10.6084/m9.figshare.14825193) and place them under
`data/` in each project folder, as described in `configs/config.yaml`.

## Contents

```
four_class/            four-class scheme: normal, incomplete fracture, Salter-Harris, other fracture
  src/                 all code (training, evaluation, scale arms, analyses)
  configs/             config.yaml (paths, seed 42, training settings) and ao_mapping.yaml (AO code rules)
  data/
    labels/            ao_codes_observed.csv: every AO code string, its class and the rule that assigned it
                       (Online Resource 1, Table S1); class_distribution.csv; unmapped_ao_codes.csv;
                       ao_mapping_changes.csv
    splits/            primary_partition.csv: the patient-level train/val/test partition (seed 42)
    manifests/         one CSV per draw or fold, listing the radiographs and their split:
                         arm_B_full_cohort_cv/                 full-cohort five-fold cross-validation
                         additional_fold_assignments/          two further fold assignments for arm B
                         arm_C_single_split_60_20_20/          ten pilot-scale single-split draws
                         arm_D_single_split_70_15_15/          five single-split draws under the pilot ratio
                         arm_E_rotating_protocol_ratio/        rotating seven-fold cross-validation, pilot ratio
                         arm_F_rotating_proportional/          rotating five-fold cross-validation, 60:20:20
                         learning_curve_nested/                nested subsamples, five draws at six sizes
                         seed_runs/                            the partition used for the run-to-run analysis
                         replication_manifest.csv              single pilot-scale draw (seed 42) written by run_experiments.py
    angular/           angular_partition.csv, angular_test.csv and expert_consensus_labels.csv for the exploratory
                       apex-direction and angulation analysis (286 radiographs read by two specialists)
    summaries/         class composition of the partition and fold sizes
five_class/            five-class scheme: normal, torus or buckle, greenstick, Salter-Harris, other fracture
                       (same layout; the angular analysis exists only in the four-class project)
checklists/            completed CLAIM 2024 and TRIPOD+AI checklists (Online Resource 2)
run_revision_analyses.py   runs the supporting analyses in both projects in sequence
SEEDS.md               the seed rule for every partition, draw and fold
requirements.txt
```

Class names in the CSV files are in Turkish: `normal`, `inkomplet_kirik` (incomplete fracture), `salter_harris`,
`diger_kirik` (other fracture), `torus_buckle` and `greenstick`. In `expert_consensus_labels.csv`, `kemik_tutulumu`
records bone involvement (`tek_kemik` one bone, `cift_kemik` both bones, `yok` none), `apex_direction` is `volar` or
`dorsal`, `alignment_category` is `acceptable`, `borderline` or `unacceptable`, and `angle_degrees` is the consensus
angulation. Comments in the source code are in Turkish.

## Environment

Python 3.11.5, PyTorch 2.5.1 with CUDA 12.4, torchvision 0.20.1, scikit-learn 1.9.1 and Ultralytics 8.4.166, on a single
NVIDIA GeForce RTX 3090 (24 GB). Install PyTorch for your CUDA version first, then:

```
pip install -r requirements.txt
```

## Running

All commands are run from inside a project folder (`four_class/` or `five_class/`).

1. Inventory and class mapping: `python -m src.inventory --config configs/config.yaml`
2. Patient-level partition: `python -m src.split` (or use `data/splits/primary_partition.csv` directly)
3. Configuration benchmark (eight configurations): `python -m src.run_experiments`
4. Ensemble with test-time augmentation: `python -m src.ensemble_stage1`
5. Scale arms, run-to-run analysis and angular analysis: `python -m src.yeniden --asama <stage>`, where the stages
   are `kohort`, `tekrar` (arm C), `protokol` (arm D), `cv` (arm B), `cvp` (arm E), `cvo` (arm F), `tohum` and
   `asama2` (angular analysis)
6. Supporting analyses: `python -m src.revizyon --asama <stage>`, where the stages are `kontrol`, `tahmin`,
   `kalibrasyon`, `dondurme`, `e7`, `analiz`, `tohum`, `egri`, `nadir`, `adim`, `pilot`, `kat` and `gurultu`
   (`python run_revision_analyses.py --proje4 four_class --proje5 five_class --mod tam --opsiyonel` runs them in both
   projects in sequence)
7. Robustness, permutation and negative-control analyses: `python -m src.dayaniklilik`

The scripts expect the primary partition at `outputs/stage1_splits.csv`; copy `data/splits/primary_partition.csv` there
or pass it with `--manifest`. Each script documents its arguments in its header and with `--help`. The manifests in `data/manifests/` reproduce the
exact cohorts used in the article; each script can also regenerate them from the seed rule in `SEEDS.md`.

## Reproducibility note

Every partition, draw and fold is fixed by a seed, so the cohorts can be regenerated exactly. Because some GPU
operations are nondeterministic, exact regeneration of an individual training run cannot be guaranteed even with a
fixed seed; the article reports the run-to-run variation of the reference configuration across ten seeds.

## Licenses

Code: MIT (`LICENSE`). Data files under `*/data/`: CC BY 4.0 (`LICENSE-DATA.md`). GRAZPEDWRI-DX is distributed under
CC BY 4.0 by its authors; please cite their article (Nagy et al., Sci Data 9:222, 2022) when using these files.
