import requests, zipfile, io, pathlib
url = 'https://data.worldclim.org/v2.1/base/wc2.1_30s_elev.zip'
outdir = pathlib.Path('data/processed')
outdir.mkdir(parents=True, exist_ok=True)
print('Downloading', url)
r = requests.get(url, stream=True, timeout=120)
r.raise_for_status()
print('Download complete, size', len(r.content))
z = zipfile.ZipFile(io.BytesIO(r.content))
print('Contains', z.namelist()[:10])
z.extractall(path=outdir)
files = list(outdir.glob('*elev*.tif'))
print('Extracted files:', files)
