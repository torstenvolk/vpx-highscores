"""Run on the cabinet Mac, then commit index.html to refresh Pages."""
import datetime, html, json
from pathlib import Path
from urllib.request import urlopen
root=Path.home()/'.pinmame/nvram'
games={'GoldenEye':'sega/whitestar/gldneye','Guns N’ Roses':'dataeast/version3/gnr_300','Shrek':'stern/sam/shr_141','Centaur':'bally/as-2518-35/centaur','4 Aces':'','Fish Tales':'','Genie':'','Guns Limited Edition':'dataeast/version3/gnr_300','Halloween':'','The Fog':''}
cards=[]; total=0
for title,path in games.items():
    rows=[]
    if path:
        rom=path.split('/')[-1]; data=(root/(rom+'.nv')).read_bytes()
        m=json.load(urlopen('https://raw.githubusercontent.com/tomlogic/pinmame-nvram-maps/main/maps/'+path+'.map.json'))
        base={'centaur':512,'shr_141':0x2100000}.get(rom,0)
        def field(f):
            if 'offsets' in f: return bytes(data[int(i,16)-base] for i in f['offsets'])
            start=int(f['start'],16)-base
            return data[start:start+f['length']]
        for e in m['high_scores']:
            b=field(e['score'])
            digits=''.join(format(v>>4,'x') for v in reversed(b)) if rom=='centaur' else b.hex()
            if e['score']['encoding']=='int': score=int.from_bytes(b,'little')
            elif digits.isdecimal(): score=int(digits)
            else: continue
            name=field(e['initials']).split(b'\0')[0].decode('ascii').strip() if 'initials' in e else ''
            rows.append(f'<tr><th>{html.escape(e["label"])}</th><td>{html.escape(name)}</td><td>{score:,}</td></tr>')
    note=''
    msg={'Centaur':'Saved score contains an unverified leading digit.',
         'Genie':'ROM installed; no verified cabinet score yet.',
         'Fish Tales':'Awaiting ft_l5 ROM and cabinet save.',
         'Halloween':'Awaiting medusa ROM and cabinet save.'}.get(title,'No verified save found.')
    folder=Path.home()/'Documents/vp/tables'
    if title=='Genie':
        from genie_score import high_game
        try:
            score=high_game((root/'genie.nv').read_bytes())
        except FileNotFoundError:
            msg='Waiting for the first cabinet save.'
        except ValueError:
            msg='Cabinet save found; score field could not be verified.'
        else:
            if score:
                rows.append(f'<tr><th>High Game to Date</th><td></td><td>{score:,}</td></tr>')
            else:
                msg='Cabinet save connected. No nonzero High Game to Date recorded.'
    if title=='4 Aces':
        lines=(folder/'aces/user/fouraces.txt').read_text().splitlines()
        if len(lines)!=13: raise ValueError('Unexpected 4 Aces save format')
        for i,(score,name) in enumerate(zip(lines[2:7],lines[7:12]),1):
            rows.append(f'<tr><th>#{i}</th><td>{html.escape(name)}</td><td>{int(score):,}</td></tr>')
    if title=='The Fog':
        save=folder/'The Fog/user/The_Fog_1979.txt'
        if save.exists():
            lines=save.read_text().splitlines()
            if len(lines)!=12: raise ValueError('Unexpected Fog save format')
            initials=''.join((' ABCDEFGHIJKLMNOPQRSTUVWXYZ')[int(x)] for x in lines[8:11])
            rows.append(f'<tr><th>High score</th><td>{html.escape(initials)}</td><td>{int(lines[1]):,}</td></tr>')
        else:
            note='Table default, verified on the playfield; no saved override found.'
            rows.append('<tr><th>High score</th><td>HRZ</td><td>150,000</td></tr>')
    if title=='Guns Limited Edition': note='Shares the Guns N’ Roses ROM leaderboard.'
    else: total+=len(rows)
    cards.append('<article><h2>'+title+'</h2>'+('<table>'+''.join(rows)+'</table>' if rows else '<p>'+msg+'</p>')+(f'<p>{note}</p>' if note else '')+'</article>')
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>VPX scoreboards</title><style>*{box-sizing:border-box}body{background:#101722;color:#eef3f7;font:16px system-ui;margin:auto;max-width:1250px;padding:5vw}header,footer{color:#a9bac9}b{color:#64e7c3;letter-spacing:.14em}h1{font-size:clamp(2.8rem,7vw,5rem);letter-spacing:-.06em;margin:.15em 0;color:white}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr));gap:16px;margin:2rem 0}article{background:#192433;padding:22px;border-radius:12px;border-top:3px solid #437067}h2{margin:0 0 1rem}table{width:100%;border-collapse:collapse;font:14px ui-monospace,monospace}th,td{text-align:left;padding:8px 0;border-top:1px solid #354150}td:last-child{text-align:right;color:#80f5d4}p{color:#afbdca}a{color:#80f5d4}</style><header><b>VIRTUAL PINBALL / CABINET RECORDS</b><h1>High scores</h1>"""
Path('index.html').write_text(page+f'{len(games)} tables · {total} distinct leaderboard entries · Snapshot {datetime.date.today()}</header><main>'+''.join(cards)+'</main><footer>Machine leaderboards may include factory scores. Decoded using <a href="https://github.com/tomlogic/pinmame-nvram-maps">PinMAME NVRAM Maps</a>.</footer></html>')
print(total,'entries')
