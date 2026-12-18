"""Validate candidate selection and resumption without invoking a model."""
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import shutil

root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as temp:
    folder=Path(temp)
    for name in ('production.py','catalog.js'):
        shutil.copyfile(root/name,folder/name)
    def queue(*args):
        command=[sys.executable,folder/'production.py','--output',temp,*args]
        return run(command,capture_output=True,text=True,check=True).stdout.splitlines()
    def write(art):
        (folder/'inventory.js').write_text('const inventory = '+json.dumps({'art':art})+';\n')
    write({})
    lines=queue('--missing')
    assert len({line.split('\t')[0] for line in lines})==384
    assert len({line.split('\t')[1] for line in lines})==384
    assert queue('01--P01')==[lines[0]]
    write({'01--P01':{'animals':'both'}})
    (folder/'01--P02.png').touch()
    assert queue('--missing')==lines[2:]
    assert (folder/'01--P02.png').stat().st_size==0
    print('384 unique prompt jobs and resume test passed')
