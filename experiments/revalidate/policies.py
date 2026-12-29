"""Plan verification from an archived set of observations and prior mismatches."""
from random import Random

def schedule(archive,history,seed,slots=32):
    xs=list(archive)
    if len(xs)<slots: raise ValueError('Archive too small')
    signatures={x:sum(1<<j for j,changed in enumerate(history) if x in changed)
                for x in xs}
    def greedy(sig):
        possible=0
        for v in sig.values(): possible|=v
        pending=possible
        plan=[]
        for _ in range(slots):
            if not possible: return xs[:slots]
            x=max(xs,key=lambda a:(sig[a]&pending).bit_count())
            plan.append(x)
            pending=(pending&~sig[x]) or possible
        return plan
    shuffled=xs[:]
    Random(17000+seed).shuffle(shuffled)
    control=xs[:]
    Random(18000+seed).shuffle(control)
    return dict(oldest=xs[:slots],random=shuffled[:slots],
        density=sorted(xs,key=int.bit_count,reverse=True)[:slots],
        output=sorted(xs,key=lambda x:archive[x].bit_count(),reverse=True)[:slots],
        frequency=sorted(xs,key=lambda x:signatures[x].bit_count(),reverse=True)[:slots],
        coverage=greedy(signatures),
        scrambled=greedy(dict(zip(xs,(signatures[x] for x in control)))))
