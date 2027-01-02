# Whisper drifts by up to a quarter second: pin every phrase to the real gaps in the waveform.
import json,re,subprocess
d=json.load(open('../../story/marathon-car/voice.words.json'))['words']
e=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i','voice.mp3','-af','silencedetect=n=-35dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
A=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)];B=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]
T=open('script.txt').read().split();assert len(T)==len(d),(len(T),len(d))
P=[]                                   # phrases: after . , ? except the few commas read without a gap
cur=[]
for i,t in enumerate(T):
    if t in('"Go',):pass
    cur.append(i)
    if t!='St.' and re.search(r'[.,?!:]"?$',t):P.append(cur);cur=[]
st=[0]+B[:-1] if len(B)>=len(A) else [0]+B;en=A
print(len(P),len(st),len(en));assert len(P)==len(st)==len(en)
out=[]
for p,a,b in zip(P,st,en):
    s0,s1=d[p[0]]['start'],d[p[-1]]['end']
    for i in p:
        f=lambda x:round(a+(x-s0)/max(s1-s0,.001)*(b-a),3)
        out.append({'word':T[i],'start':f(d[i]['start']),'end':f(d[i]['end'])})
json.dump({'words':out},open('voice.words.json','w'),indent=1)
