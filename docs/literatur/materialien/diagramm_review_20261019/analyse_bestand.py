"""Read-only audit of saved H2 results; no optimizer or model changes."""
from pathlib import Path
import csv, json, hashlib, math
from datetime import datetime, timezone

ROOT = Path(r'C:\Forschungsarbeit\Opt_H2_Meric-h2')
OUT = Path(__file__).resolve().parent
JOBS = {'Hamburg–Moorburg':'20261019_020603UTC_afc269fd5fec'}
SCENARIOS = {'reference':'S0','red_monthly':'S1','red_hourly':'S2','off_grid':'S3'}
hashes, checks, records, decompositions = {}, [], [], []

def read(path):
    content = path.read_bytes()
    hashes[str(path)] = hashlib.sha256(content).hexdigest()
    return list(csv.DictReader(content.decode('utf-8-sig').splitlines()))

def check(name, actual, expected, rtol=1e-8, atol=1e-5):
    ok = math.isclose(actual,expected,rel_tol=rtol,abs_tol=atol)
    checks.append({'check':name,'actual':actual,'expected':expected,'passed':ok})
    if not ok: raise AssertionError(name)

for site, job in JOBS.items():
    base=ROOT/'outputs_h2/gui_runs'/job/'runs/000_D0/runs/baseline'
    comparison={row['scenario']:row for row in read(base/'scenario_comparison.csv')}
    previous_factors=None
    for native,sid in SCENARIOS.items():
        path=base/native
        meta_path=path/'run_metadata.json'
        meta_bytes=meta_path.read_bytes()
        hashes[str(meta_path)]=hashlib.sha256(meta_bytes).hexdigest()
        meta=json.loads(meta_bytes)
        source=meta['input']['emission_factor_sources']['operational']
        assert source['site_id']=='hamburg_moorburg' and source['source_zone']=='DE'
        assert meta['scenario']==native
        s=read(path/'summary.csv')[0]
        h=read(path/'hourly_operation.csv')
        n=len(h)
        times=[datetime.fromisoformat(x['timestamp']) for x in h]
        check(site+sid+' hours',n,8784,atol=0)
        check(site+sid+' step',sum((b-a).total_seconds()==3600 for a,b in zip(times,times[1:])),8783,atol=0)
        check(site+sid+' annualization',float(s['annualization_factor']),1,atol=0)
        factors=[float(x['grid_emission_factor_kg_co2e_per_mwh']) for x in h]
        if previous_factors is not None:
            check(site+sid+' same factor series',sum(a!=b for a,b in zip(factors,previous_factors)),0,atol=0)
        previous_factors=factors
        energy=math.fsum(float(x['grid_import_mwh']) for x in h)
        mass=math.fsum(float(x['h2_demand_kg']) for x in h)
        emission=math.fsum(float(x['grid_import_mwh'])*f for x,f in zip(h,factors))
        intensity=emission/mass
        cost=float(s['objective_eur_per_year'])/mass
        q=energy/mass
        fw=emission/energy if energy>1e-8 else None
        mean=math.fsum(factors)/n
        total=math.fsum(float(x['rf_nbo_electricity_mwh']) for x in h)
        check(site+sid+' delivered mass',mass,float(s['annual_h2_delivered_kg']))
        check(site+sid+' grid energy',energy,float(comparison[native]['annual_grid_import_mwh']))
        check(site+sid+' direct emission product',emission,float(s['annual_grid_emissions_kg_co2e']))
        check(site+sid+' emission intensity',intensity,float(s['operational_emission_intensity_kg_co2e_per_kg_h2']))
        check(site+sid+' LCOH',cost,float(s['lcoh_eur_per_kg_h2']))
        check(site+sid+' mean/timing identity',q*mean+(q*(fw-mean) if fw is not None else 0),intensity)
        records.append(dict(site=site,job=job,scenario=sid,profile='D0',hours=n,
            lcoh_eur2023_per_kg=cost,delivered_kg=mass,grid_mwh=energy,grid_kwh_per_kg=q*1000,
            grid_share=energy/total,weighted_factor_kg_per_mwh=fw,mean_factor_kg_per_mwh=mean,
            direct_intensity_kg_per_kg=intensity,regulatory_intensity_kg_per_kg=float(s['regulatory_emission_intensity_kg_co2e_per_kg_h2']),
            constant_same_series_mean_contribution=q*mean,timing_deviation_from_same_mean=intensity-q*mean,
            storage_t=float(s['h2_storage_capacity_kg'])/1000,
            mean_delivery_equivalent_storage_hours=float(s['h2_storage_capacity_kg'])/(mass/n),
            summary_path=str(path/'summary.csv')))
    a,b=[next(x for x in records if x['site']==site and x['scenario']==sid) for sid in ('S1','S2')]
    qa,qb=a['grid_kwh_per_kg']/1000,b['grid_kwh_per_kg']/1000
    fa,fb=a['weighted_factor_kg_per_mwh'],b['weighted_factor_kg_per_mwh']
    amount=(qb-qa)*(fb+fa)/2
    mix=(fb-fa)*(qb+qa)/2
    delta=b['direct_intensity_kg_per_kg']-a['direct_intensity_kg_per_kg']
    check(site+' symmetric difference identity',amount+mix,delta)
    decompositions.append(dict(site=site,comparison='S2 minus S1',delta=delta,
        specific_grid_amount_component=amount,weighted_factor_component=mix,
        lcoh_difference=b['lcoh_eur2023_per_kg']-a['lcoh_eur2023_per_kg'],
        note='Algebraic decomposition of saved outcomes; not causal identification or system emissions.'))

with (OUT/'bestandskennzahlen.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
for p,old in hashes.items():
    if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=old: raise AssertionError('Input modified: '+p)
receipt=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),input_sha256=hashes,
             checks=checks,decomposition=decompositions,model_runs_performed=0,
             input_files_unchanged=True,scope='Four saved Hamburg D0 cases; metadata-bound site and arithmetic checks, no full model validation')
(OUT/'pruefnachweis.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'cases':records,'decomposition':decompositions,'checks':len(checks),'passed':all(c['passed'] for c in checks)},ensure_ascii=False,indent=2))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none'})
colors={'S0':'#636363','S1':'#0072B2','S2':'#009E73','S3':'#CC79A7'}
fig,axes=plt.subplots(1,1,figsize=(8,5.7),squeeze=False)
axes=axes.ravel()
for ax,site in zip(axes,JOBS):
    for r in [x for x in records if x['site']==site]:
        ax.scatter(r['direct_intensity_kg_per_kg'],r['lcoh_eur2023_per_kg'],color=colors[r['scenario']],s=75)
        ax.annotate(r['scenario'],(r['direct_intensity_kg_per_kg'],r['lcoh_eur2023_per_kg']),xytext=(6,6),textcoords='offset points')
    ax.set_title(site+' · D0');ax.grid(alpha=.2);ax.set_axisbelow(True)
    ax.set_xlabel('Zugerechneter Direct-Netzstrombeitrag\n[kg CO₂e/kg gelieferter H₂; Anbietermaß]')
axes[0].set_ylabel('Modellierte Wasserstoffgestehungskosten\n[EUR₂₀₂₃/kg gelieferter H₂]')
fig.suptitle('Kosten und Netzstromemissionen der gespeicherten Szenarien',fontweight='bold')
fig.text(.02,.02,'2024 · 8.784 Stunden · 3,65 Mio. kg H₂/a · Abgabe am 300-bar-Speicher · kostenoptimale Neuauslegung\nElectricity Maps Direct; keine vollständige H₂-LCA. S3: kein Netzimport. Einzelne Szenarien, keine Paretofront.\nQuelle: gespeicherte GUI-Aufträge vom 19.10.2026; Dateibindung und Nachrechnung in pruefnachweis.json.',fontsize=8)
fig.tight_layout(rect=(0,.15,1,.94))
for ext in ('png','svg'): fig.savefig(OUT/f'kosten_netzemissionen.{ext}',dpi=180)
plt.close(fig)

fig,axes=plt.subplots(1,1,figsize=(8,5.5),squeeze=False)
axes=axes.ravel()
for ax,r in zip(axes,decompositions):
    vals=[r['specific_grid_amount_component'],r['weighted_factor_component'],r['delta']]
    ax.bar(['Netzstrommenge\nje kg H₂','Bezugsgewichteter\nEmissionsfaktor','Gesamtdifferenz'],vals,color=['#0072B2','#E69F00','#636363'])
    for i,v in enumerate(vals):ax.annotate(f'{v:+.3f}',(i,v),xytext=(0,-14 if v<0 else 5),textcoords='offset points',ha='center',fontsize=10)
    ax.axhline(0,color='black',lw=.8);ax.set_title(r['site']);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
axes[0].set_ylabel('Änderung des Direct-Netzstrombeitrags\n[kg CO₂e/kg gelieferter H₂]')
fig.suptitle('S2 minus S1: rechnerische Zerlegung des Emissionsunterschieds',fontweight='bold')
fig.text(.02,.02,'D0 · 2024 · gleiche stündliche Faktorreihe je Standort; symmetrische Produktzerlegung I = q × f̄_bezug.\nDeskriptive Identität, keine kausale Wirkung und keine vermiedenen Stromsystememissionen.\nQuelle: gespeicherte GUI-Aufträge vom 19.10.2026; 1 kg H₂ am Ausgang des 300-bar-Speichers.',fontsize=8)
fig.tight_layout(rect=(0,.16,1,.94))
axes[0].margins(y=.2)
for ext in ('png','svg'): fig.savefig(OUT/f'emissionszerlegung.{ext}',dpi=180)
plt.close(fig)
