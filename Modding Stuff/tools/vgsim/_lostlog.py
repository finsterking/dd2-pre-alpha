import json, sys
import vgsim.carddb as cdb
from vgsim.engine import Game
from vgsim.train import deck, make_player
def replay(run, opp, which=0, loser=True):
    rows=[json.loads(l) for l in open(f'vgsim/runs/train/{run}/fights.jsonl',encoding='utf8')]
    rs=[x for x in rows if x['b']==opp and (x['winner']!=0)==loser]
    r=rs[which]
    a,b=deck(r['a']),deck(r['b']); s=r['seed']
    ag=[make_player(r['p1'],s*2+1,a),make_player(r['p2'],s*2+2,b)]
    g=Game(cdb.load_db(),a,b,seed=s,first=r['first'],log=True)
    while not g.over:
        moves=g.legal_moves(); i=g.pending[0]; g.apply(ag[i].choose(g,moves))
    assert g.winner==r['winner'] and g.turn==r['turns'], (g.winner,g.turn,r['winner'],r['turns'])
    return g,r
if __name__=="__main__":
    g,r=replay(sys.argv[1],sys.argv[2],int(sys.argv[3]))
    print('k',r['k'],'first',g.first,'turns',g.turn,'damage',r['damage'])
    for l in g.log_lines:
        if any(w in l for w in (" pays "," looks at"," reveals","Soul Charge","Energy Charge","mulligan")): continue
        print(l[:175])
