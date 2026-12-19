"""Recover missing or empty application modules from the installed release only."""
from pathlib import Path
import os
import sys
import tempfile
import zipfile


def check(root, snapshot=False):
    app=root/'manu'
    archive=root/'boot-modules.zip'
    if snapshot:
        files=sorted(app.glob('*.py'))
        if not files or any(not p.stat().st_size for p in files):
            raise RuntimeError('Module MANU vide')
        tmp=archive.with_suffix('.tmp')
        with zipfile.ZipFile(tmp,'w') as z:
            for p in files:z.write(p,p.name)
        os.replace(tmp,archive)
        return
    if not archive.is_file():return
    with zipfile.ZipFile(archive) as z:
        version=app/'__init__.py'
        if version.exists() and version.stat().st_size and version.read_bytes()!=z.read(version.name):
            return
        for name in z.namelist():
            if Path(name).name!=name or not name.endswith('.py'):continue
            path=app/name
            if path.exists() and path.stat().st_size:continue
            data=z.read(name)
            if not data:continue
            compile(data,name,'exec')
            with tempfile.NamedTemporaryFile(dir=app,delete=False) as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(f.name,path)
            print('Module MANU restauré',name,flush=True)


if __name__=='__main__':
    check(Path('/opt/manu'),'--snapshot' in sys.argv)
