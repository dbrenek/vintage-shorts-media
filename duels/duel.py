"""Player vs. player reel: two jersey backs, the numbers land as the narrator says them.

python3 duel.py script ID                      -> narration text
python3 duel.py build ID voice.mp3 words.json out.mp4
python3 duel.py frame ID out.png               -> last frame, to check the layout without a voice
Rows and narration live in duels.json. <1a> marks the word where row 1's left number lands.
Numbers are NHL regular season. No photos, team names or marks.
"""
import sys,json,os,re,subprocess,html,base64
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H);W=H+'/work';os.makedirs(W,exist_ok=True)
sys.path.insert(0,R+'/deepbench')
D={d['id']:d for d in json.load(open(H+'/duels.json'))}
TAG=re.compile(r'<(\w+)>')
def script(i): return TAG.sub('',D[i]['script'])
def marks(i):
    m={};n=0
    for t in D[i]['script'].split():
        g=TAG.match(t)
        if g: m[g[1]]=n
        n+=1
    return m
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
def jersey(name,num,side):
    body,trim,ink=(('#1C2A3A','#C9A24A','#EFE6D2') if side=='a' else ('#EFE6D2','#B2272D','#B2272D'))
    fs=min(58,int(520/max(len(name),1)))
    return f'''<svg viewBox="0 0 500 520"><path d="M165 26 Q250 66 335 26 L420 62 Q470 90 482 170 L498 372 L412 386 L398 250 L398 506 L102 506 L102 250 L88 386 L2 372 L18 170 Q30 90 80 62Z" fill="{body}" stroke="#0d141c" stroke-width="7" stroke-linejoin="round"/>
<path d="M165 26 Q250 66 335 26 L322 20 Q250 50 178 20Z" fill="{trim}"/><rect x="105" y="424" width="290" height="20" fill="{trim}"/><rect x="105" y="454" width="290" height="20" fill="{trim}"/>
<path d="M7 312 L92 326 L90 344 L5 330Z M493 312 L408 326 L410 344 L495 330Z" fill="{trim}"/>
<text x="250" y="142" text-anchor="middle" font-family="O" font-size="{fs}" letter-spacing="2" fill="{ink}">{html.escape(name)}</text>
<text x="250" y="376" text-anchor="middle" font-family="S" font-size="{230 if len(num)<2 else 205}" fill="{ink}" stroke="{trim if side=='a' else '#1C2A3A'}" stroke-width="5">{num}</text></svg>'''
def page(i):
    d=D[i];e=html.escape;win=lambda x,y:(lambda p,q:'a' if p>q else 'b' if q>p else '')(*(float(v.replace(',','')) for v in (x,y)))
    rows=''.join(f'<div class="r" data-w="{'' if l=='GAMES' else win(a,b)}"><b class="n a" data-k="{k}a">{a}</b><span>{e(l)}</span><b class="n b" data-k="{k}b">{b}</b></div>' for k,(l,a,b) in enumerate(d['rows'],1))
    F=R+'/tools/fonts/'
    return f'''<meta charset=utf-8><style>@font-face{{font-family:S;src:url(data:font/ttf;base64,{b64(F+'AlfaSlabOne-Regular.ttf')})}}@font-face{{font-family:O;src:url(data:font/ttf;base64,{b64(F+'OswaldBold.ttf')})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1920px;background:#15202c;color:#EFE6D2;font-family:O;position:relative;overflow:hidden}}
.half{{position:absolute;top:0;width:540px;height:1920px}}#ha{{left:0;background:#7d1f24}}#hb{{right:0;background:#22384f}}
#line{{position:absolute;left:532px;width:16px;top:0;height:1920px;background:#EFE6D2}}
#t{{position:absolute;top:150px;left:60px;right:60px;text-align:center;font:400 84px/1 S;background:#EFE6D2;color:#15202c;padding:24px 10px 28px;border:7px solid #15202c;white-space:nowrap}}
.j{{position:absolute;top:350px;width:490px}}#ja{{left:22px}}#jb{{right:22px}}.nm{{position:absolute;top:880px;width:520px;text-align:center;font-size:54px;line-height:1.1}}#na{{left:6px}}#nb{{right:6px}}
#vs{{position:absolute;top:530px;left:465px;width:150px;height:150px;border-radius:50%;background:#C9A24A;color:#15202c;border:8px solid #15202c;display:grid;place-items:center;font:400 66px S}}
#rows{{position:absolute;top:975px;left:44px;right:44px;background:#15202c;border:6px solid #EFE6D2}}.r{{display:grid;grid-template-columns:300px 1fr 300px;align-items:center;height:118px;border-bottom:3px solid #3b4a5a}}.r:last-child{{border:0}}
.r span{{text-align:center;font-size:35px;line-height:1.1;letter-spacing:1px}}.n{{font:400 74px/1 S;text-align:center;opacity:0}}.w{{background:#C9A24A;color:#15202c;height:118px;display:grid;place-items:center}}
#q{{position:absolute;top:1478px;left:44px;right:44px;text-align:center;font:400 76px/1.05 S;background:#EFE6D2;color:#B2272D;border:7px solid #15202c;padding:18px 10px 24px}}#q i{{font-style:normal;color:#15202c}}
#bg{{position:absolute;width:156px;left:462px;top:712px}}</style><body><div class="half" id="ha"></div><div class="half" id="hb"></div><div id="line"></div><div id="t"><span>{e(d['title'])}</span></div>
<div class="j" id="ja">{jersey(*d['a'][1:],'a')}</div><div class="j" id="jb">{jersey(*d['b'][1:],'b')}</div><div id="vs">VS</div><img id="bg" src="data:image/png;base64,{b64(R+'/hockey/badge.png')}">
<div class="nm" id="na">{e(d['a'][0])}</div><div class="nm" id="nb">{e(d['b'][0])}</div><div id="rows">{rows}</div><div id="q"><i>{e(d['q'][0])}</i><br>{e(d['q'][1])}</div></body>'''
FIT="()=>{for(const [b,s] of [['#t','#t span']]){const x=document.querySelector(b),y=document.querySelector(s);let f=84;while(y.offsetWidth>900&&f>40){f-=2;x.style.fontSize=f+'px'}}}"
JS='''([t,T])=>{const E=(s,d)=>{let x=Math.max(0,Math.min(1,(t-s)/d));return 1-Math.pow(1-x,3)},$=i=>document.getElementById(i);
const s=E(-.12,.4);$('ja').style.transform=`translateX(${-560*(1-s)}px)`;$('jb').style.transform=`translateX(${560*(1-s)}px)`;$('vs').style.transform=`scale(${.4+.6*E(.1,.3)})`;
let k=s.toFixed(3)+E(.1,.3).toFixed(3);
document.querySelectorAll('.r').forEach((r,i)=>{const a=r.children[0],b=r.children[2],q=T.Q,ta=T[(i+1)+'a']??q,tb=T[(i+1)+'b']??q;r.children[1].style.opacity=t>=Math.min(ta,tb)-.35?1:.0;
[[a,ta],[b,tb]].forEach(([n,z])=>{const p=E(z,.2);n.style.opacity=p;k+=p.toFixed(2)});const d=t>=Math.max(ta,tb)+.45;a.classList.toggle('w',d&&r.dataset.w=='a');b.classList.toggle('w',d&&r.dataset.w=='b');k+=d+r.children[1].style.opacity});
const q=E(T.Q-.1,.3);$('q').style.opacity=q;$('q').style.transform=`translateY(${60*(1-q)}px)`;return k+q.toFixed(3)}'''
def frame(i,out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.set_content(page(i));g.evaluate('document.fonts.ready');g.wait_for_timeout(200);g.evaluate(FIT);g.evaluate(JS,[99,{'Q':1}]);g.screenshot(path=out);b.close()
def build(i,voice,words,out):
    from playwright.sync_api import sync_playwright
    from reel import loud
    S=[w for w in json.load(open(words)) if w.get('type','word')=='word' and re.search(r'\w',w['text'])]
    want=script(i).split();N=lambda s:re.sub(r'[^a-z]','',s.lower())
    assert [N(w['text']) for w in S]==[N(w) for w in want],('word timings do not match the script',len(S),len(want))
    LEAD=.12;T={k:S[n]['start']+LEAD for k,n in marks(i).items()};end=S[-1]['end']+LEAD+1.6;fps=30;tmp=f'{W}/{i}_v.mp4'
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-r',str(fps),'-c:v','png','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.set_content(page(i));g.evaluate('document.fonts.ready');g.wait_for_timeout(200);g.evaluate(FIT);last=None
        for f in range(int(end*fps)):
            k=g.evaluate(JS,[f/fps,T])
            if k!=last: shot=g.screenshot();last=k
            ff.stdin.write(shot)
        b.close()
    ff.stdin.close();assert ff.wait()==0
    raw=f'{W}/{i}.wav'
    a=f"[0:a]aresample=48000:resampler=soxr,afade=t=in:d=0.015,adelay={int(LEAD*1000)}:all=1[v];[1:a]aresample=48000,atrim=0:{end:.2f},volume=-19dB,afade=t=in:d=0.6,afade=t=out:st={end-1.2:.2f}:d=1.2[m];[v][m]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={end:.3f},aformat=channel_layouts=stereo[x]"
    subprocess.run(['ffmpeg','-v','error','-y','-i',voice,'-i',R+'/deepbench/music.mp3','-filter_complex',a,'-map','[x]','-t',f'{end:.3f}','-ar','48000','-c:a','pcm_s24le',raw],check=True)
    loud(raw,tmp,out);print('built',out,round(end,1))
if __name__=='__main__':
    c=sys.argv[1]
    print(script(sys.argv[2])) if c=='script' else frame(*sys.argv[2:]) if c=='frame' else build(*sys.argv[2:])
