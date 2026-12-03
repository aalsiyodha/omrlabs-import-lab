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

# Use distribution-maintained, licensed static binaries as independent sources.
def add_external(family,slug,paths,license_path,origin):
    if not license_path.is_file(): return
    target=dest/slug;target.mkdir(exist_ok=True)
    lic=target/'LICENSE-distribution.txt';shutil.copy2(license_path,lic)
    for p in paths:
        if not p.is_file(): continue
        data=p.read_bytes();sha=hashlib.sha256(data).hexdigest()
        if any(e['sha256']==sha for e in entries):continue
        name=sha[:10]+'-'+p.name; (target/name).write_bytes(data)
        entries.append(dict(family=family,file=slug+'/'+name,sha256=sha,bytes=len(data),license=slug+'/'+lic.name,origin=origin,variant='distribution-static'))
    if any(e['family']==family for e in entries) and family in missing:missing.remove(family)
for family,slug,pkg,pattern in [
    ('DejaVu Sans','dejavusans','fonts-dejavu-core','dejavu/DejaVuSans*.ttf'),
    ('DejaVu Serif','dejavuserif','fonts-dejavu-core','dejavu/DejaVuSerif*.ttf'),
    ('Liberation Serif','liberationserif','fonts-liberation2','liberation2/LiberationSerif*.ttf'),
    ('Liberation Sans','liberationsans','fonts-liberation2','liberation2/LiberationSans*.ttf'),
    ('Liberation Mono','liberationmono','fonts-liberation2','liberation2/LiberationMono*.ttf'),
    ('Tinos','tinos','fonts-croscore','croscore/Tinos*.ttf'),
    ('Arimo','arimo','fonts-croscore','croscore/Arimo*.ttf'),
    ('Cousine','cousine','fonts-croscore','croscore/Cousine*.ttf')]:
    add_external(family,slug,pathlib.Path('/usr/share/fonts/truetype').glob(pattern),pathlib.Path('/usr/share/doc')/pkg/'copyright',pkg)
# Historical upstream snapshots, resolved by date and recorded by exact revision.
for year in [2017,2019,2021,2023,2025]:
    try:
        rev=subprocess.check_output(['git','-C',str(source),'rev-list','-1','--before='+str(year)+'-12-31','HEAD'],text=True).strip()
        if not rev:continue
        for family,slug in [('Lora','lora'),('Montserrat','montserrat'),('Roboto','roboto'),('Open Sans','opensans'),('Tinos','tinos'),('Arimo','arimo'),('Cousine','cousine')]:
            for category in ['ofl','apache','ufl']:
                base=category+'/'+slug
                paths=subprocess.check_output(['git','-C',str(source),'ls-tree','-r','--name-only',rev,base],text=True).splitlines()
                licenses=[p for p in paths if pathlib.PurePosixPath(p).name in ['OFL.txt','LICENSE.txt','LICENSE','UFL.txt']]
                if not licenses:continue
                target=dest/slug/str(year);target.mkdir(parents=True,exist_ok=True)
                lic=target/'LICENSE.txt';lic.write_bytes(subprocess.check_output(['git','-C',str(source),'show',rev+':'+licenses[0]]))
                for path in [p for p in paths if p.lower().endswith(('.ttf','.otf')) and '/static/' not in p][:12]:
                    data=subprocess.check_output(['git','-C',str(source),'show',rev+':'+path]);sha=hashlib.sha256(data).hexdigest()
                    if any(e['sha256']==sha for e in entries):continue
                    name=sha[:10]+'-'+pathlib.PurePosixPath(path).name;(target/name).write_bytes(data)
                    entries.append(dict(family=family,file=slug+'/'+str(year)+'/'+name,sha256=sha,bytes=len(data),license=slug+'/'+str(year)+'/LICENSE.txt',revision=rev,year=year,variant='historical'))
                if any(e['family']==family for e in entries) and family in missing:missing.remove(family)
                break
    except Exception as e: print('Historical snapshot failed',year,str(e))

if not entries or not any(x['family']=='Lora' for x in entries): raise RuntimeError('Required fonts missing')
(dest/'manifest.json').write_text(json.dumps(dict(source='https://github.com/google/fonts',revision=revision,entries=entries,missing=missing),indent=2))
print('Published candidates:',len(entries),'missing:',missing)
