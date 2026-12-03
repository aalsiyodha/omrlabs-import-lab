import json, pathlib, hashlib, subprocess, shutil
root=pathlib.Path.cwd()
source=root/'google-fonts-source'
dest=root/'vendor/fonts'
catalog=json.loads((root/'fonts-catalog.json').read_text())
dest.mkdir(parents=True,exist_ok=True)
revision=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
entries=[];missing=[]
for family,slug in catalog:
    folder=next((source/d/slug for d in ['ofl','apache','ufl'] if (source/d/slug).is_dir()),None)
    if folder is None:
        missing.append(family);continue
    licenses=[p for p in folder.iterdir() if p.is_file() and p.name in ['OFL.txt','LICENSE.txt','LICENSE','UFL.txt']]
    fonts=sorted(folder.glob('*.ttf'))+sorted(folder.glob('*.otf'))
    if not licenses or not fonts:
        missing.append(family);continue
    target=dest/slug;target.mkdir(exist_ok=True)
    for p in licenses: shutil.copy2(p,target/p.name)
    for p in fonts:
        shutil.copy2(p,target/p.name)
        data=p.read_bytes()
        entries.append(dict(family=family,file=slug+'/'+p.name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),license=slug+'/'+licenses[0].name))
if not entries or not any(x['family']=='Lora' for x in entries): raise RuntimeError('Required fonts missing')
(dest/'manifest.json').write_text(json.dumps(dict(source='https://github.com/google/fonts',revision=revision,entries=entries,missing=missing),indent=2))
print('Published candidates:',len(entries),'missing:',missing)
