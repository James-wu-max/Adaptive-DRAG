"""Preregistered paired statistics for Relation-D; labels remain offline."""
from pathlib import Path
import argparse,json,math,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]


def holm(values):
    running=0;result={}
    for i,(p,key) in enumerate(sorted((p,key) for key,p in values.items())):
        running=max(running,min(1,(len(values)-i)*p));result[key]=running
    return result


def paired_test(reference,candidate,seed=20261030,iterations=10000):
    assert set(reference)==set(candidate)
    datasets=list(dict.fromkeys(k[0] for k in reference));rng=np.random.default_rng(seed);n_total=len(reference)
    boot_em=np.zeros(iterations);boot_f1=np.zeros(iterations);boot_a=np.zeros(iterations);boot_b=np.zeros(iterations);perm_f1=np.zeros(iterations);perm_saving=np.zeros(iterations);wins=losses=0;delta_em=delta_f1=0;sum_a=sum_b=0;dataset_results={}
    for d in datasets:
        keys=sorted(k for k in reference if k[0]==d);a=[reference[k] for k in keys];b=[candidate[k] for k in keys];n=len(keys)
        de=np.array([y['em']-x['em'] for x,y in zip(a,b)]);df=np.array([y['f1']-x['f1'] for x,y in zip(a,b)]);ta=np.array([x['total_tokens'] for x in a],dtype=float);tb=np.array([y['total_tokens'] for y in b],dtype=float)
        w=sum(x['em']==0 and y['em']==1 for x,y in zip(a,b));l=sum(x['em']==1 and y['em']==0 for x,y in zip(a,b));wins+=w;losses+=l;delta_em+=de.mean()/len(datasets);delta_f1+=df.mean()/len(datasets);sum_a+=ta.sum();sum_b+=tb.sum()
        idx=rng.integers(0,n,size=(iterations,n));boot_em+=de[idx].mean(axis=1)/len(datasets);boot_f1+=df[idx].mean(axis=1)/len(datasets);boot_a+=ta[idx].sum(axis=1);boot_b+=tb[idx].sum(axis=1)
        signs=rng.integers(0,2,size=(iterations,n),dtype=np.int8)*2-1;perm_f1+=(signs*df).mean(axis=1)/len(datasets);perm_saving+=(signs*(ta-tb)).sum(axis=1)
        dataset_results[d]={'n':n,'gained_correct':w,'lost_correct':l,'delta_em':float(de.mean()),'delta_f1':float(df.mean()),'token_ratio':float(tb.sum()/ta.sum())}
    discordant=wins+losses;pem=sum(math.comb(discordant,k) for k in range(wins,discordant+1))/2**discordant if discordant else 1.0
    pvalues={'em':pem,'f1':float((1+np.sum(perm_f1>=delta_f1-1e-12))/(iterations+1)),'tokens':float((1+np.sum(perm_saving>=sum_a-sum_b-1e-8))/(iterations+1))};adjusted=holm(pvalues);ratio=float(sum_b/sum_a)
    return {'n_pairs':n_total,'datasets':dataset_results,'delta_macro_em':float(delta_em),'delta_macro_f1':float(delta_f1),'total_token_ratio':ratio,'ci95_unadjusted_stratified_bootstrap':{'em_delta':np.quantile(boot_em,[.025,.975]).tolist(),'f1_delta':np.quantile(boot_f1,[.025,.975]).tolist(),'token_ratio':np.quantile(boot_b/boot_a,[.025,.975]).tolist()},'p_one_sided_unadjusted':pvalues,'p_holm_family3':adjusted,'point_target_em_f1_up_token_ratio_at_most_point80':delta_em>0 and delta_f1>0 and ratio<=.80,'all_three_direction_tests_holm_below_point05':all(v<.05 for v in adjusted.values()),'statistical_seed':seed,'iterations':iterations,'scope':'Within each comparison the EM/F1/token tests form one Holm family. Intervals unadjusted; token null tests any decrease, not the population20percent margin. Paired bootstrap stratified by dataset; permutation preserves pairs and dataset weights.'}


def load_records(run):
    p=Path(run)/'analysis/scored_records.json';rows=json.loads(p.read_text());result={}
    for r in rows:result.setdefault(r['method'],{})[(r['dataset'],r['id'])]=r
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run-dir',type=Path,required=True);parser.add_argument('--ablation-run-dir',type=Path);parser.add_argument('--ablation-questions',type=Path);args=parser.parse_args();data=load_records(args.run_dir);rel=data['Relation-D'];result={}
    for reference in ('DRAG-Full','DRAG-NoRetDebate','Relation-D-NoGate'):
        if reference in data:result[reference]=paired_test(data[reference],rel)
    if args.ablation_run_dir:
        other=load_records(args.ablation_run_dir)['Relation-D-NoGate'];ids=set(other)
        if args.ablation_questions:assert ids=={(r['dataset'],r['id']) for line in args.ablation_questions.read_text().splitlines() for r in [json.loads(line)]}
        assert ids<=set(rel)
        result['Relation-D-NoGate_ABL400']=paired_test(other,{k:v for k,v in rel.items() if k in ids})
    out=args.run_dir/'analysis/paired_statistics.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'out':str(out),'comparisons':result},ensure_ascii=False))


if __name__=='__main__':main()
