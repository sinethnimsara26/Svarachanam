"""Bounded review assembly; acquire originals first. A failed pair cannot hide good pairs."""
import argparse
import json
import os
from pathlib import Path
import tempfile

from prepare_nasal_batch import prepare, digest
from review_tail_batch import save


def assemble(binary, manifest, out):
    data=json.loads(manifest.read_bytes())
    if len(data)>20 or len({p['id'] for p in data})!=len(data):
        raise ValueError('Expected at most 20 distinct pairs')
    pairs=[]; failures={}; names={}
    media=out/'media'; media.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as name:
        root=Path(name)
        for i, pair in enumerate(data):
            stage=root/str(i); stage.mkdir(); (stage/'raw').mkdir()
            try:
                if pair.get('hold_reason'): raise ValueError(pair['hold_reason'])
                for t in pair['tokens']:
                    leaf=t['file']
                    if leaf!=Path(leaf).name: raise ValueError('Unsafe leaf')
                    os.link(out/'raw'/leaf,stage/'raw'/leaf)
                save(stage/'manifest.json',[pair])
                prepare(binary,stage,stage/'manifest.json')
                examined=json.loads((stage/'inventory.json').read_bytes())['pairs'][0]
                if any(t['qualification']['status']=='REJECT' for t in examined['tokens']):
                    raise ValueError(' | '.join(', '.join(t['qualification']['reasons']) for t in examined['tokens']))
                pairs.append(examined)
                for f in (stage/'media').glob('*.wav'):
                    if f.name in names: raise ValueError('Duplicate derivative')
                    names[f.name]=f
            except (OSError,RuntimeError,ValueError) as error:
                failures[pair['id']]=str(error)
        if not pairs: raise ValueError(f'No prepared pairs: {failures}')
        for leaf, source in names.items():
            if (media/leaf).exists() and digest(media/leaf)!=digest(source): raise ValueError('Conflicting published bytes')
        for leaf, source in names.items():
            if not (media/leaf).exists(): source.replace(media/leaf)
        save(root/'inventory.json',{'schema':'svarachanam.nasal-batch/v1','policy':'pilot-2','pairs':pairs,'holds':failures})
        (root/'inventory.json').replace(out/'inventory.json')
    print(f'{len(pairs)} published; held: {failures}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('binary',type=Path);p.add_argument('manifest',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();assemble(a.binary,a.manifest,a.out)
