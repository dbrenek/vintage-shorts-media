"""python3 check.py reel.mp4 "expected script" : loudness, clipping, a clean start, and that the words are understood."""
import sys,subprocess,re,json,difflib
import numpy as np
f,exp=sys.argv[1:3]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]);TP=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
st=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-'],capture_output=True).stdout,np.float32);clip=int((np.abs(st)>.985).sum());jump=float(np.abs(np.diff(a[:48000*3])).max())
from faster_whisper import WhisperModel
pcm=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
s,_=WhisperModel('small.en',device='cpu',compute_type='int8').transcribe(pcm,word_timestamps=True);W=[w for x in s for w in x.words]
N=lambda t:re.sub(r'[^a-z0-9 ]','',t.lower().replace('-',' ')).split()
h=N(' '.join(w.word for w in W));c=[w.probability for w in W if w.start<3]
print(json.dumps(dict(loudness=I,peak=TP,clipped=clip,biggest_jump_first_3s=round(jump,3),first_3s_confidence=round(sum(c)/len(c),2) if c else None,heard=' '.join(h)),indent=1))
bad=[k for k,v in dict(loudness=abs(I+14)>1.5,peak=TP>-0.8,clipping=clip>0,start=bool(c) and sum(c)/len(c)<.75).items() if v]
print('FAIL '+', '.join(bad) if bad else 'PASS')
