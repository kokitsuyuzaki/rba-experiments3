"""Summarise the public training logs of the final-model run (event files in the authors' public
model repository) to compare with the article (number of epochs) and with the public checkpoint.

Run: /data/conda/envs/rba3-grail/bin/python -I scripts/grail/final_model_logs.py
"""
import sys
import glob
from pathlib import Path

import pandas as pd
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import RAW, TABLES

rows = []
for f in sorted(glob.glob(str(RAW / 'hf' / 'model_repo' / 'outputs' / 'final_model' / 'logs' / '*' / 'events*'))):
    ea = EventAccumulator(f, size_guidance={'scalars': 0})
    ea.Reload()
    tags = ea.Tags()['scalars']
    if 'epoch/val_auroc' not in tags:
        continue
    au = ea.Scalars('epoch/val_auroc')
    tr = ea.Scalars('train/total_loss')
    best = max(au, key=lambda e: e.value)
    rows.append(dict(log_folder=Path(f).parent.name, n_epochs_logged=len(au), first_epoch_index=au[0].step, last_epoch_index=au[-1].step,
                     first_training_step=tr[0].step, last_training_step=tr[-1].step,
                     validation_auroc_last=au[-1].value, validation_auroc_max=best.value, epoch_of_max=best.step,
                     validation_accuracy_last=ea.Scalars('epoch/val_accuracy')[-1].value,
                     provenance='reaggregated (public event files of the final-model run)'))
pd.DataFrame(rows).to_csv(TABLES / 'grail_final_model_logs.tsv', sep='\t', index=False)
print(pd.DataFrame(rows).T.to_string())
