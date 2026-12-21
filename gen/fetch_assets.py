"""Stiahne CC0 textúry a modely z Poly Haven a obrazy (public domain) z Wikimedia Commons do assets/."""
import json, os, re, sys, time, urllib.parse, urllib.request, concurrent.futures as cf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'generic-client/1.0'}
TEX = """plastered_wall_04 white_stucco cobblestone_square patterned_cobblestone cobblestone_05 clay_roof_tiles_03 castle_wall_slates
old_stone_wall medieval_wall_02 gravel_floor_02 stone_pavers large_square_pattern_01 leafy_grass forest_leaves_02 aerial_grass_rock asphalt_02 brick_gravel
castle_brick_02_red herringbone_parquet diagonal_parquet marble_01 large_floor_tiles_02 dark_wood large_sandstone_blocks_01
velour_velvet bark_platanus granite_tile""".split()
MOD = """Chandelier_03 Chandelier_01 lantern_chandelier_01 GothicCabinet_01 GothicCommode_01 gothic_statue marble_bust_01 horse_statue_01
ornate_mirror_01 fancy_picture_frame_02 large_castle_door large_iron_gate cannon_01 vintage_grandfather_clock_01 kite_shield
ornate_medieval_mace antique_estoc treasure_chest brass_candleholders ArmChair_01 WoodenChair_01 vintage_cabinet_01 round_wooden_table_01
ClassicConsole_01 Sofa_01 wine_barrel_01 brass_goblets mantel_clock_01 shrub_02 shrub_04 jacaranda_tree""".split()

def get(url, dst=None, tries=3):
    if dst and os.path.exists(dst):
        return
    for i in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
            break
        except Exception as e:
            if i == tries - 1:
                print('FAIL', url, e); return
            time.sleep(3)
    if dst is None:
        return b
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(b)

def tex(a):
    f = json.loads(get('https://api.polyhaven.com/files/' + a))
    for k, n in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm')):
        if k not in f:
            print('missing', a, k, list(f)); continue
        get(f[k]['2k']['jpg']['url'], f'{ROOT}/assets/tex/{a}_{n}.jpg')

def model(a):
    f = json.loads(get('https://api.polyhaven.com/files/' + a))
    g = f['gltf']['1k']['gltf']
    d = f'{ROOT}/assets/models/{a}/'
    get(g['url'], d + a + '.gltf')
    for rel, i in g['include'].items():
        if '..' in rel or rel.startswith('/'):
            continue
        get(i['url'], d + rel)

PAINT = ['Maria Theresia Meytens', 'Franz I Stephan Holy Roman Emperor Meytens portrait', 'Archduchess Maria Christina portrait painting',
         'Albert Duke of Saxe-Teschen portrait', 'Pressburg 1787 painting', 'Pressburg coronation Maria Theresa painting', 'Pressburg Schloss engraving 18th century', 'Bernardo Bellotto Schloss Hof',
         'Joseph II portrait painting Batoni', 'Nikolaus Esterhazy portrait painting', 'Franz Anton Maulbertsch painting', 'Rudolf von Alt Pressburg']
def paint():
    man = {}
    for q in PAINT:
        u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', generator='search', gsrnamespace=6,
            gsrlimit=6, gsrsearch=q + ' filetype:bitmap', prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1024))
        r = json.loads(get(u) or b'{}')
        for p in r.get('query', {}).get('pages', {}).values():
            ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
            lic = m.get('LicenseShortName', {}).get('value', '')
            if 'public domain' not in lic.lower() and 'cc0' not in lic.lower() and 'PD' not in lic:
                continue
            n = re.sub(r'[^A-Za-z0-9]+', '_', p['title'][5:].rsplit('.', 1)[0])[:60] + '.jpg'
            get(ii['thumburl'], f'{ROOT}/assets/paintings/{n}')
            man[n] = dict(title=p['title'], page=ii['descriptionurl'], licence=lic, artist=re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', ''))[:120], w=ii['width'], h=ii['height'])
            time.sleep(1)
    json.dump(man, open(f'{ROOT}/assets/paintings/manifest.json', 'w'), indent=1, ensure_ascii=False)

if __name__ == '__main__':
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(tex, TEX)); list(ex.map(model, MOD))
    print('ph done')
    paint()
    print('done')
