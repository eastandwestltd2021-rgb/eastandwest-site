"""City data for the guide: one place that both the pages and w/guide.json read."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
REGIONS = [
    ('בנגקוק והסביבה', ['bangkok', 'ayutthaya', 'kanchanaburi', 'khao-yai']),
    ('הצפון', ['chiang-mai', 'chiang-rai', 'pai', 'sukhothai']),
    ('החוף המערבי', ['phuket', 'krabi', 'phi-phi', 'khao-lak', 'khao-sok', 'koh-lanta', 'koh-lipe']),
    ('המפרץ', ['koh-samui', 'koh-phangan', 'koh-tao', 'hua-hin']),
    ('המזרח', ['pattaya', 'koh-samet', 'koh-chang', 'koh-kood']),
]
PIC = {  # photo, what it shows
    'bangkok': ('media/p2/c-bangkok-960.webp', 'הארמון המלכותי ומקדש בודהה האזמרגד, בנגקוק'),
    'chiang-mai': ('media/p2/c-chiang-mai-960.webp', 'ואט פרה סינג בעיר העתיקה של צ׳יאנג מאי'),
    'chiang-rai': ('media/p2/cr-white-960.webp', 'המקדש הלבן בצ׳יאנג ראי'),
    'pattaya': ('media/p2/c-pattaya-960.webp', 'מקדש האמת בפאטאיה'),
    'hua-hin': ('media/p2/hh-station-1067.webp', 'תחנת הרכבת הישנה של הואה הין'),
    'koh-phangan': ('media/p2/c-koh-phangan-960.webp', 'חוף בקו פאנגאן'),
    'koh-samui': ('media/p2/c-koh-samui-960.webp', 'סלעי הגרניט על החוף בקו סמוי'),
    'khao-lak': ('media/p2/c-khao-lak-960.webp', 'סלע המפרש באיי סימילאן'),
    'khao-sok': ('media/p2/g-khao-lak-2-1100.webp', 'שלושת הצוקים באגם צ׳או לאן'),
    'phuket': ('media/p2/c-phuket-960.webp', 'כף פרומתפ בדרום פוקט'),
    'krabi': ('media/p2/g-krabi-3-1100.webp', 'סירות עץ על החוף בקרבי'),
    'phi-phi': ('media/p2/c-phi-phi-960.webp', 'שני המפרצים של קו פי פי מהתצפית'),
}
NOTE = {  # said on the page, before anyone books
    'koh-chang': 'לפני שמזמינים בודקים את אזהרות המסע לאזור הגבול עם קמבודיה.',
    'koh-kood': 'לפני שמזמינים בודקים את אזהרות המסע לאזור הגבול עם קמבודיה.',
}
def city(slug):
    d = json.load(open(ROOT / '_build/data/cities' / f'{slug}.json', encoding='utf-8'))
    if slug in PIC:
        d['pic'], d['alt'] = PIC[slug]
        assert (ROOT / d['pic']).exists(), d['pic']
    d['page'] = f'destinations/{slug}-attractions.html'
    if slug in NOTE: d['note'] = NOTE[slug]
    return d
def cities(): return [city(s) for _, g in REGIONS for s in g]
def write_json():
    out = []
    for d in cities():
        o = {k: d[k] for k in ('slug', 'he', 'hook', 'days', 'best_months', 'season', 'xy', 'page')}
        for k in ('pic', 'alt', 'note'):
            if k in d: o[k] = d[k]
        o['arrive'] = [{k: a[k] for k in ('from', 'how', 'time')} for a in d['arrive'][:3]]
        o['attractions'] = [{k: a[k] for k in ('he', 'cat', 'why', 'time', 'best', 'tip')} for a in d['attractions']]
        out.append(o)
    p = ROOT / 'w/guide.json'
    p.write_text('[\n' + ',\n'.join(json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in out) + '\n]\n', encoding='utf-8')
    return p.stat().st_size, sum(len(o['attractions']) for o in out)
if __name__ == '__main__': print(write_json())
