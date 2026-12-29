import csv,statistics
for file in ('pilot.csv','times.csv'):
    with open(file) as f: rows=list(csv.DictReader(f))
    for metric in (['ns'] if file=='pilot.csv' else ['ns','cpu_ns']):
        for ticks in [1,8,64]:
            times={}
            for method in ['scalar','lookup','hand','generated']:
                measures=[int(r[metric])/int(r.get('repeats',1)) for r in rows
                          if r['method']==method and int(r['ticks'])==ticks]
                assert len(measures)==15
                times[method]=round(statistics.median(measures)/1000,2)
            print(file,metric,ticks,times)
for ticks in (1,8,64):
    by_run=[]
    for file in ['times.csv']+[f'run{i}.csv' for i in range(2,6)]:
        with open(file) as f: rows=list(csv.DictReader(f))
        medians={}
        for m in ['scalar','lookup','hand','generated']:
            samples=[int(r['ns'])/int(r['repeats'])/1000 for r in rows if int(r['ticks'])==ticks and r['method']==m]
            assert len(samples)==15
            medians[m]=statistics.median(samples)
        by_run.append(medians)
    print(ticks,{m:[round(r[m],2) for r in by_run] for m in medians})
    print('median of medians', {m:round(statistics.median(r[m] for r in by_run),2) for m in medians})
