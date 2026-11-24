"""Default run performs actual model fitting and evaluation on bundled data."""
import argparse
from pathlib import Path
import config as C

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--play',choices=list(C.GAMES))
    p.add_argument('--method',choices=C.METHODS,default='tree')
    p.add_argument('--generate-data',action='store_true')
    a=p.parse_args();root=Path(__file__).resolve().parent;data=root/'data/sample/moves.csv'
    if a.generate_data:
        from src.data import generate
        generate(data)
    if a.play:
        from src.play import play
        play(a.play,a.method)
    else:
        from src.evaluate import run
        run(data,root/'results/sample')
if __name__=='__main__':main()
