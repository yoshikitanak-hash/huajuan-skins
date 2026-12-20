"""Build public themes, or supply a directory of personal PNGs and a separate output folder."""
import argparse, json, hashlib, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MIME = {'.json':'application/json','.css':'text/css','.png':'image/png','.txt':'text/plain'}

def build(theme, out, art=None):
    config = json.loads((theme/'theme.json').read_text('utf8'))
    key = theme.name
    if art:
        config['id'] = 'huajuan-personal-' + key
        config['name'] = {'fortress':'要塞都市','tape':'終わらない夏','school':'放課後','winter':'赤い冬','autumn':'秋の記憶'}[key]
    image = (art/(key+'.png') if art else theme/'background.png').read_bytes()
    if not image.startswith(b'\x89PNG\r\n\x1a\n') or len(image)>10485760:
        raise ValueError(key+' requires a PNG up to 10 MiB')
    notice = ('Personal wallpaper. No license to the image is granted. Do not redistribute.' if art else
              'Graphic design by Huajuan contributors, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/')
    files = {'theme.json':(json.dumps(config,ensure_ascii=False,indent=2)+'\n').encode(),
             'theme.css':(theme/'theme.css').read_bytes(),'background.png':image,
             'LICENSE.txt':(notice+'\n\n'+(ROOT.parent/'LICENSE').read_text('utf8')).encode()}
    manifest = dict(packageVersion=1,themeId=config['id'],version='1.0.0',skinApiVersion=1,
                    minClientVersion='1.5.19',platforms=['windows','macos'],
                    capabilities=['background','tokens','safe-css'],
                    publisher={'id':'local' if art else 'yoshikitanak-hash','displayName':'Personal' if art else '画卷 Huajuan'},
                    license='LicenseRef-Personal AND MIT' if art else 'CC-BY-4.0 AND MIT',
                    provenance={'aiGenerated':True,'summary':'AI-assisted design. '+notice},
                    files=[dict(path=k,mediaType=MIME[Path(k).suffix],bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in files.items()],
                    createdAt='2026-12-20T00:00:00Z')
    out.mkdir(parents=True,exist_ok=True)
    path = out/(key+'.zip')
    with zipfile.ZipFile(path,'w') as z:
        for k,v in {'manifest.json':json.dumps(manifest,ensure_ascii=False).encode(),**files}.items():
            z.writestr(zipfile.ZipInfo(k,(2026,12,20,0,0,0)),v,zipfile.ZIP_DEFLATED)
    path.with_suffix('.zip.sha256').write_bytes((hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n').encode())

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--art',type=Path)
    cli.add_argument('--out',type=Path)
    args = cli.parse_args()
    if args.art and (not args.out or args.out.resolve().is_relative_to(ROOT.parent)):
        cli.error('Choose --out outside the repository for personal packages')
    for folder in sorted((ROOT/'themes').iterdir()):
        if folder.is_dir():
            build(folder,args.out or ROOT/'packages',args.art)
