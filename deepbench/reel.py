"""Deep Bench daily reel: Back of the Card (Beer League), yesterday's answer first, no answer for today's card.

python3 reel.py script N            -> prints the narration for day N (day 1 = 22 Dec 2026) and saves work/N.json
python3 reel.py build N voice.mp3 words.json out.mp4 [music.mp3]
words.json: [{"text","start","end"}, ...] from ElevenLabs (creative_get_flow_run_status -> words)
"""
import sys,json,os,re,subprocess,html,hashlib,urllib.request
H=os.path.dirname(os.path.abspath(__file__));W=os.path.join(H,'work');os.makedirs(W,exist_ok=True)
POS={'C':'center','LW':'left wing','RW':'right wing','D':'defense','G':'goalie','W':'wing','F':'forward'}
ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def say(n):
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+('-'+ONES[n%10] if n%10 else '')
    if n<1000: return ('a' if n//100==1 else ONES[n//100])+' hundred'+(' and '+say(n%100) if n%100 else '')
    return (ONES[n//1000])+' thousand'+((', ' if n%1000>99 else ' and ')+say(n%1000).replace('a hundred','one hundred') if n%1000 else '')
cap=lambda s:s[0].upper()+s[1:]
# Drew, 22 Dec 2026: two weeks of saying what Deep Bench is (through 5 Jan 2027 = day 15), then playful only.
LAST_EXPLAIN=15
EXPLAIN=["This is one of five free hockey games on Deep Bench. New puzzles every day, and no sign-up. Play at deep bench games dot com.",
 "Deep Bench is a free hockey trivia site. Five games a day, from easy to brutal. Find it at deep bench games dot com.",
 "It's from Deep Bench, where you can play five free hockey games a day, or start a league with your group chat. That's deep bench games dot com."]
PLAY=["And no looking it up. We'll know.","Your dad probably knows this one. Ask him.","If you got him before the goals came up, go ahead and brag.",
 "Wrong guesses are welcome. The worse, the better.","Somebody in the comments is about to argue about this one.","Be honest. Did you say it out loud?","If you had this card in your bike spokes, we're sorry."]
def caption(n):
    h=f"Back of the Card no. {n}. "
    if n<=LAST_EXPLAIN: return h+"Who is he?\n\nLeave your guess in the comments. The answer opens tomorrow’s reel.\n\nDeep Bench is our free hockey trivia site: five new games every day, no sign-up. Play today’s card: https://deepbenchgames.com/#card/beer\n\n#TheBarnTapes #HockeyTrivia #NHL"
    q=["Who is he? No looking it up.","Name him. Then ask your dad.","Who is he? Wrong answers are welcome too.","You know this one. Or you think you do."][n%4]
    return h+q+"\n\nAnswer in tomorrow’s reel.\n\nhttps://deepbenchgames.com/#card/beer\n\n#TheBarnTapes #HockeyTrivia #NHL"
FRESH='--fresh' in sys.argv
if FRESH: sys.argv.remove('--fresh')
def cards():
    p=os.path.join(W,'puzzles.json')
    q=urllib.request.Request('https://deepbenchgames.com/puzzles.json',headers={'User-Agent':'Mozilla/5.0'})
    try: open(p,'wb').write(urllib.request.urlopen(q,timeout=30).read())
    except Exception as e:
        if not os.path.exists(p): raise
    return json.load(open(p))['card']
def nhl(z): return [r for r in z['r'] if not r[1].endswith('(WHA)') and r[2]>0]
def info(z):
    R=nhl(z);g=z['p']=='G';n=len({r[0] for r in R})
    best=max(R,key=lambda r:r[3] if g else r[5])
    return dict(name=z['n'],p=z['p'],goalie=g,R=R,seasons=n,big=sum(r[3] for r in R),best=best[3] if g else best[5],by=best[0],
      years=f"{R[0][0]}–{R[-1][0]+1}",gp=sum(r[2] for r in R),pts=0 if g else sum(r[5] for r in R),so=sum(r[6] for r in R) if g else 0)
def data(n):
    C=cards();t=info(C[(n-1)%len(C)]);y=info(C[(n-2)%len(C)]) if n>1 else None
    # a player traded mid-season has two rows; use the season total for the "best year" line
    tot={};k=3 if t['goalie'] else 5
    for r in t['R']: tot[r[0]]=tot.get(r[0],0)+r[k]
    t['by']=max(tot,key=tot.get);t['best']=tot[t['by']];return t,(None if FRESH else y)
def script(n):
    t,y=data(n);L=[]
    if y: L.append(f"Yesterday's card was {y['name']}.")
    where='in net' if t['goalie'] else ('on defense' if t['p']=='D' else 'at '+POS[t['p']] if t['p']=='C' else 'on the '+POS[t['p']])
    a=f"{cap(say(t['seasons']))} seasons {where}. {cap(say(t['big']))} {'wins' if t['goalie'] else 'goals'}. In his best year, he "
    a+=f"won {say(t['best'])} games." if t['goalie'] else f"put up {say(t['best'])} points."
    if t['R'][-1][0]>=2017: a=a.replace('. In his best',' through twenty eighteen. In his best')
    L+=[("Here's today's. " if y else "Here's today's card. ")+a,"So, who is he? Leave your guess in the comments. The answer comes tomorrow."]
    L.append(EXPLAIN[n%len(EXPLAIN)] if n<=LAST_EXPLAIN else PLAY[n%len(PLAY)])
    s='\n\n'.join(L);json.dump(dict(n=n,script=s),open(f'{W}/{n}.json','w'));return s
CSS='''@font-face{font-family:Z;src:url(Z)}@font-face{font-family:F;src:url(F)}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:#f7a85b;color:#121212;font-family:F;font-weight:600;overflow:hidden;position:relative}
.a{position:absolute;left:70px;right:70px}.top{top:135px;height:150px;display:flex;align-items:center;gap:20px;font:700 50px Z}.top svg{width:76px;height:76px}.top img{width:150px;height:150px;margin-left:auto}
#y{top:480px}#y p{font-size:50px}#y h1{font:700 176px/.94 Z;margin:26px 0 40px;letter-spacing:-3px}#y dl{display:flex;gap:20px}#y dl div{flex:1;background:#fff;border:5px solid #121212;border-radius:20px;padding:22px 26px}#y dt{font-size:32px}#y dd{margin:0;font:700 74px/1.05 Z}
#h{top:290px;font:700 108px/1 Z;letter-spacing:-2px}
#c{top:440px;background:#fff;border:6px solid #121212;border-radius:26px;overflow:hidden}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th{font-size:30px;background:#121212;color:#fff;padding:12px 0;text-align:right}td{font-size:var(--f);height:var(--r);text-align:right;border-bottom:2px solid #ddd;padding:0}
th:first-child,td:first-child{text-align:left;padding-left:26px}th:last-child,td:last-child{padding-right:30px}.k{display:inline-block;width:150px;height:calc(var(--r)*.5);background:#121212;border-radius:6px;vertical-align:middle}th:nth-child(2),td:nth-child(2){text-align:left}
tfoot td{font:700 50px Z;height:84px;border:0;border-top:5px solid #121212}td.hi,tr.hi td{background:#f7a85b}
#b{top:1500px;display:flex;align-items:center;justify-content:space-between;gap:30px;background:#121212;color:#fff;border-radius:22px;padding:28px 36px;font:700 58px/1.05 Z;min-height:140px}#b small{font:600 38px/1.2 F}
#n{width:104px;height:104px;border-radius:50%;background:#f7a85b;color:#121212;display:grid;place-items:center;font:700 76px Z;flex:none}'''
def badge():
    import base64;return 'data:image/png;base64,'+base64.b64encode(open(os.path.join(H,'..','hockey','badge.png'),'rb').read()).decode()
def page(t,y):
    e=html.escape;g=t['goalie'];R=t['R'];r=min(44,int(840/len(R)));G=['GP','W','SO'] if g else ['GP','G','A','PTS']
    f=lambda z:f'''{open(H+'/icon.svg').read()}'''
    row=lambda x:''.join(f'<td>{v}</td>' for v in ([x[2],x[3],x[6]] if g else x[2:6]))
    yb=''
    if y: yb=f'''<div class="a" id="y"><p>Yesterday’s card was</p><h1>{'<br>'.join(e(w) for w in y['name'].split(' ',1))}</h1><dl><div style="flex:1.75"><dt>Years</dt><dd style="white-space:nowrap">{y['years']}</dd></div><div><dt>{'Wins' if y['goalie'] else 'Goals'}</dt><dd>{y['big']}</dd></div><div><dt>{'Shutouts' if y['goalie'] else 'Points'}</dt><dd>{y['so'] if y['goalie'] else y['pts']:,}</dd></div></dl></div>'''
    foot=[t['gp'],t['big'],t['so']] if g else [t['gp'],t['big'],sum(x[4] for x in R),t['pts']]
    css=CSS.replace('url(Z)','url(ZF)').replace('url(F)','url(FF)')
    return f'''<meta charset=utf-8><style>{css}</style><body style="--r:{r}px;--f:{min(34,int(r*.78))}px"><div class="a top">{f(0)}<span>Back of the Card</span><img src="{badge()}"></div>{yb}
<h1 class="a" id="h">Who is this?</h1><div class="a" id="c"><table><thead><tr><th>Season<th>Team{''.join(f'<th>{x}' for x in G)}</tr></thead><tbody>{''.join(f'<tr data-y="{x[0]}"><td>{x[0]}–{(x[0]+1)%100:02d}</td><td><i class="k"></i></td>{row(x)}</tr>' for x in R)}</tbody><tfoot><tr><td colspan=2>NHL totals</td>{''.join(f'<td>{v}</td>' for v in foot)}</tr></tfoot></table></div>
<div class="a" id="b"><span id="bt"></span><b id="n"></b></div></body>'''
JS='''(t,T)=>{const $=i=>document.getElementById(i),E=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)},y=$('y'),q=T.y?E((t-T.flip)/.45):1;
if(y){y.style.transform=`translateX(${-1150*q}px)`}$('h').style.transform=$('c').style.transform=`translateX(${1150*(1-q)}px)`;
const R=[...document.querySelectorAll('tbody tr')],a=T.seas,b=T.goals-.1;R.forEach((r,i)=>{const s=a+(b-a)*i/R.length;r.style.opacity=t>=s?1:0;r.className=t>=T.best&&t<T.who&&+r.dataset.y==T.by?'hi':''});
const F=[...document.querySelectorAll('tfoot td')];F.forEach((c,i)=>{c.style.opacity=t>=T.goals?1:0;c.className=i==T.col&&t>=T.goals&&t<T.best?'hi':''});
const B=$('b'),n=$('n');let s='',k='';if(t>=T.who&&t<T.who+T.pre+3){s='Who is he?';const c=t-(T.who+T.pre);k=c<0?'3':String(3-Math.min(2,Math.floor(c)))}else if(t>=T.site){s=(T.ad?'deepbenchgames.com':'Comment your guess')+'<br><small>'+(T.ad?'Five free hockey games a day':'Answer in tomorrow’s reel')+'</small>'}else if(t>=T.who+T.pre+3){s='Comment your guess<br><small>Answer in tomorrow’s reel</small>'}
B.style.display=s?'flex':'none';if($('bt').innerHTML!=s)$('bt').innerHTML=s;n.textContent=k;n.style.display=k?'grid':'none';
return [Math.round(q*200),R.filter(r=>r.style.opacity==1).length,F[0].style.opacity,[...document.querySelectorAll('tr,td')].map((e,i)=>e.classList.contains('hi')?i:'').join(''),s,k].join('|')}'''
def fonts():
    d=os.path.join(H,'fonts')
    if not os.path.exists(d+'/ZillaSlab-Bold.ttf'):
        os.makedirs(d,exist_ok=True)
        for u,f in(('https://raw.githubusercontent.com/google/fonts/main/ofl/zillaslab/ZillaSlab-Bold.ttf','ZillaSlab-Bold.ttf'),('https://raw.githubusercontent.com/google/fonts/main/ofl/librefranklin/LibreFranklin%5Bwght%5D.ttf','LibreFranklin.ttf')): urllib.request.urlretrieve(u,d+'/'+f)
    import base64;b=lambda f:'data:font/ttf;base64,'+base64.b64encode(open(d+'/'+f,'rb').read()).decode()
    return b('ZillaSlab-Bold.ttf'),b('LibreFranklin.ttf')
def build(n,voice,words,out,music=None):
    from playwright.sync_api import sync_playwright
    t,y=data(n);S=json.load(open(words));S=[w for w in S if w.get('type','word')=='word'];N=lambda s:re.sub(r"[^a-z]",'',s.lower())
    def at(seq,frm=0):
        q=[N(x) for x in seq.split()];i=next(i for i in range(len(S)) if S[i]['start']>=frm and [N(w['text']) for w in S[i:i+len(q)]]==q);return S[i]['start'],S[i+len(q)-1]['end']
    LEAD,GAP=.25,3.0
    seas=at(f"{say(t['seasons'])} seasons")[0];goals=[w for w in S if N(w['text'])==('wins' if t['goalie'] else 'goals') and w['start']>seas][0]
    gi=at(say(t['big']).replace(',',''),seas)[0];best=at('in his best year')[0];w0,w1=at('who is he');cut=w1+.32;site=at(' '.join((EXPLAIN[n%len(EXPLAIN)] if n<=LAST_EXPLAIN else PLAY[n%len(PLAY)]).split()[:4]),w1)[0];ad=n<=LAST_EXPLAIN
    L=lambda x:x+LEAD
    T=dict(y=bool(y),flip=L(S[[N(w['text']) for w in S].index('heres')]['start'])-.35 if y else 0,seas=L(seas),goals=L(gi),best=L(best),by=t['by'],who=L(w0)-.1,pre=L(cut)-(L(w0)-.1),site=L(site)+GAP,ad=ad,col=2 if t['goalie'] else 2)
    end=L(S[-1]['end'])+GAP+1.0;fps=30;tmp=f'{W}/{n}_v.mp4';Z,F=fonts()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-r',str(fps),'-c:v','png','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r',str(fps),tmp],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.set_content(page(t,y).replace('url(ZF)',f'url({Z})').replace('url(FF)',f'url({F})'));g.evaluate('document.fonts.ready');g.wait_for_timeout(300)
        if y:
            g.evaluate("()=>{const h=document.querySelector('#y h1');let s=176;while(h.scrollWidth>h.clientWidth&&s>80){s-=4;h.style.fontSize=s+'px'}}")
        last=None
        for i in range(int(end*fps)):
            k=g.evaluate('([t,T])=>('+JS+')(t,T)',[i/fps,T])
            if k!=last: shot=g.screenshot();last=k
            ff.stdin.write(shot)
        b.close()
    ff.stdin.close();assert ff.wait()==0
    # sound: clean 48 kHz voice with a pause for the countdown, three soft ticks, quiet music; fades stop clicks
    a=f"[0:a]aresample=48000:resampler=soxr,asplit[v1][v2];[v1]atrim=0:{cut:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={cut-.04:.3f}:d=0.04,adelay={int(LEAD*1000)}:all=1[a1];[v2]atrim={cut:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay={int((L(cut)+GAP)*1000)}:all=1[a2];"
    inp=['-i',voice];m='[a1][a2]';c=2
    for i in range(3): inp+=['-f','lavfi','-t','0.09','-i',f'sine=f={1250 if i<2 else 1650}:r=48000'];a+=f"[{i+1}:a]afade=t=in:d=0.004,afade=t=out:st=0.02:d=0.07,volume=0.35,adelay={int((L(cut)+i)*1000)}:all=1[k{i}];";m+=f'[k{i}]';c+=1
    if music: inp+=['-i',music];a+=f"[4:a]aresample=48000,atrim=0:{end:.2f},volume=-19dB,afade=t=in:d=0.6,afade=t=out:st={end-1.2:.2f}:d=1.2[mu];";m+='[mu]';c+=1
    a+=f"{m}amix=inputs={c}:normalize=0:duration=longest,apad=whole_dur={end:.3f},aformat=channel_layouts=stereo[x]"
    raw=f'{W}/{n}.wav';subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',a,'-map','[x]','-t',f'{end:.3f}','-ar','48000','-c:a','pcm_s24le',raw],check=True)
    loud(raw,tmp,out);print('built',out,round(end,1),'s',T)
def loud(raw,vid,out):
    """Two-pass, one fixed gain. Single-pass loudnorm changes the volume as it goes and can make the start sound rough."""
    j=subprocess.run(['ffmpeg','-hide_banner','-i',raw,'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(j[j.rindex('{'):])
    gain=min(-14-float(d['input_i']),-1.5-float(d['input_tp'])+3)
    subprocess.run(['ffmpeg','-v','error','-y','-i',vid,'-i',raw,'-af',f'volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled:attack=5:release=80','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',out],check=True)
if __name__=='__main__':
    if sys.argv[1]=='caption': print(caption(int(sys.argv[2])))
    elif sys.argv[1]=='script': print(script(int(sys.argv[2])))
    else: build(int(sys.argv[2]),*sys.argv[3:])
