import requests
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, urljoin

urls = {
    'chirps_dir': 'https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/tifs/',
    'soilgrids_base': 'https://files.isric.org/soilgrids/latest/data/',
    'soilgrids_clay_dir': 'https://files.isric.org/soilgrids/latest/data/clay/',
    'soilgrids_sand_dir': 'https://files.isric.org/soilgrids/latest/data/sand/',
    'copernicus_dem_30m': 'https://copernicus-dem-30m.s3.amazonaws.com/',
    'copernicus_dem_90m': 'https://copernicus-dem-90m.s3.amazonaws.com/',
    'worldcover_root': 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/',
}

candidate_files = {
    'worldcover_candidates': [
        'ESA_WorldCover_10m_2020_v100_N20E096.tif',
        'ESA_WorldCover_10m_2020_v100_N21E096.tif',
        'ESA_WorldCover_10m_2020_v100_N22E096.tif',
        'ESA_WorldCover_10m_2020_v100_N20E097.tif',
        'ESA_WorldCover_10m_2020_v100_N21E097.tif',
        'ESA_WorldCover_10m_2020_v100_N22E097.tif',
        'ESA_WorldCover_10m_2020_v100_N23E097.tif',
        'ESA_WorldCover_10m_2020_v100_N23E098.tif',
    ],
}

s3_list_endpoints = [
    'https://copernicus-dem-30m.s3.amazonaws.com?list-type=2&max-keys=20',
    'https://copernicus-dem-90m.s3.amazonaws.com?list-type=2&max-keys=20',
    'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/?list-type=2&max-keys=20',
    'https://esa-worldcover.s3.eu-central-1.amazonaws.com/?list-type=2&max-keys=20',
]


def parse_html_links(html_text):
    links = re.findall(r'href=["\']([^"\']+)["\']', html_text)
    return links


def print_s3_listing(url):
    try:
        r = requests.get(url, timeout=30)
        print(' S3 LIST', url, '->', r.status_code)
        content = r.text
        if r.status_code == 200 and content.strip().startswith('<'):
            try:
                root = ET.fromstring(content)
                keys = [el.text for el in root.findall('.//Key') if el.text]
                print('  first keys:', keys[:20])
            except ET.ParseError as parse_err:
                print('  XML parse error:', parse_err)
        else:
            print('  response length:', len(content))
    except Exception as err:
        print('  list error:', type(err).__name__, err)


for name, url in urls.items():
    try:
        if url.endswith('/'):
            r = requests.get(url, timeout=30)
            print(f'{name} GET {r.status_code} len={len(r.text)}')
            links = parse_html_links(r.text)
            print(' first links:', links[:40])

            if name.startswith('soilgrids'):
                available = [link for link in links if link.endswith('/') or link.endswith('.vrt')]
                print(' soilgrids candidates:', available[:40])

            if name == 'chirps_dir':
                monthly = [link for link in links if link.endswith('.tif.gz')]
                print(' chirps monthly count:', len(monthly), 'example:', monthly[:12])
        else:
            r = requests.head(url, allow_redirects=True, timeout=30)
            print(f'{name} HEAD {r.status_code} len={r.headers.get("content-length","-")} type={r.headers.get("content-type","-")}')
    except Exception as e:
        print(f'{name} ERR {type(e).__name__} {e}')

for url in s3_list_endpoints:
    print_s3_listing(url)

worldcover_base = urls['worldcover_root']
for fname in candidate_files['worldcover_candidates']:
    candidate_url = urljoin(worldcover_base, fname)
    try:
        r = requests.head(candidate_url, allow_redirects=True, timeout=30)
        print('worldcover_file', fname, r.status_code, r.headers.get('content-length', '-'), r.headers.get('content-type', '-'))
    except Exception as err:
        print('worldcover_file_err', fname, type(err).__name__, err)
