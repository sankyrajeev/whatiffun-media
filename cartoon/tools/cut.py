import subprocess,re
src='../../story/fake-captain/narration.mp3'
e=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',src,'-af','silencedetect=n=-38dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
S=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)];E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]
keep=.29;cuts=[(s+keep*.55,t-keep*.45) for s,t in zip(S,E) if t-s>keep+.02]
expr='+'.join(f'between(t,{a:.3f},{b:.3f})' for a,b in cuts)
subprocess.run(['ffmpeg','-y','-v','error','-nostdin','-i',src,'-af',f"asetnsamples=64,aselect='not({expr})',asetpts=N/SR/TB",'t.wav'],check=True)
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','t.wav']));r=max(1,d/59.4);print(d,r)
subprocess.run(['ffmpeg','-y','-v','error','-nostdin','-i','t.wav','-af',f'atempo={r},loudnorm=I=-15:TP=-1.5','-ar','44100','-b:a','128k','fake-captain-voice.mp3'],check=True)
