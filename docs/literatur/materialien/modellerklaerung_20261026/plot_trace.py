"""Render the existing GUI plot from one saved result; never call a solver."""
from pathlib import Path
import sys
import hashlib
import json
from unittest.mock import patch
import socket
import subprocess
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(r'C:\Forschungsarbeit\Opt_H2_Meric-h2')
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from gui import plotting, result_loader

run=ROOT/'outputs_h2/gui_runs/20261026_111414UTC_77f1bd7725d0/runs/000_D0/runs/baseline/reference'
status=json.loads((run.parents[4]/'status.json').read_text())
assert status['state']=='completed' and status['validation_status']=='passed'
def blocked(*args,**kwargs):
    raise RuntimeError('This explanatory rendering cannot start a process or network request')

with patch.object(subprocess,'Popen',side_effect=blocked),patch.object(socket.socket,'connect',side_effect=blocked):
    bundle=result_loader.load_result_directory(run,ROOT,include_hourly=True)
    selected=plotting.hourly_frame(bundle,start='2023-01-01',hours=24,timezone='Europe/Berlin')
    original=bundle.hourly['S0'].iloc[:24]
    for name in ('pv_self_consumption_mwh','wind_self_consumption_mwh','grid_import_mwh','h2_production_kg','h2_demand_kg','h2_storage_level_kg','battery_charge_mwh','battery_energy_mwh'):
        np.testing.assert_array_equal(selected[name],original[name])
    fig=plotting.hourly_figure(selected,timezone='Europe/Berlin',title='Gespeicherter Stundenbetrieb · Hamburg 2023 · S0 · D0\nBatterie als Option berücksichtigt; optimale Größe null')
    fig.savefig(OUT/'Stundenbeispiel.png',dpi=160,bbox_inches='tight')
    plt.close(fig)
    cost=plotting.cost_components_figure(bundle.summary,title='Hamburg 2023 · S0 · D0: gespeicherte Kostenbeiträge\nBatterie als Option berücksichtigt; optimale Größe null')
    cost.savefig(OUT/'Kostenbeispiel.png',dpi=160,bbox_inches='tight')
    plt.close(cost)

proof=['Existing GUI plotting functions reused; no GUI application or optimizer started.',
       '24 plotted intervals, 8 scientific columns matched exactly to saved hourly export.',
       'Hourly view: Europe/Berlin, 2023-01-01 00:00 through 2023-01-02 00:00.',
       'One unchanged saved S0 cost row supplied to cost_components_figure.',
       'Subprocess and socket creation blocked during load/render.']
proof.append('Existing job completed '+status['finished_at_utc']+'; stored native validation_status=passed. No job started by this script.')
for path in [run/'summary.csv',run/'hourly_operation.csv',ROOT/'gui/plotting.py',ROOT/'gui/battery_plotting.py',ROOT/'gui/result_loader.py',OUT/'Stundenbeispiel.png',OUT/'Kostenbeispiel.png']:
    proof.append(hashlib.sha256(path.read_bytes()).hexdigest()+' '+str(path))
(OUT/'plot_trace.txt').write_text('\n'.join(proof)+'\n',encoding='utf-8')
print('\n'.join(proof[:5]))
