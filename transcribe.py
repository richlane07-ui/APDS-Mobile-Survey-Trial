"""APDS V0.9.10.0 desktop transcription trial. Original evidence is read only."""
import argparse, hashlib, json, re, csv, sys
from pathlib import Path
from datetime import datetime, timezone

def main():
    p=argparse.ArgumentParser(); p.add_argument('media',type=Path); p.add_argument('--register',type=Path); p.add_argument('--model',default='small.en'); p.add_argument('--output',type=Path,default=Path('Transcription Results')); a=p.parse_args()
    if not a.media.is_file(): p.error('Media file not found')
    register=json.loads(a.register.read_text(encoding='utf-8-sig')) if a.register else None
    if register:
        matches=[e for e in register['session']['events'] if e.get('filename')==a.media.name and e.get('size')==a.media.stat().st_size]
        if not matches: p.error('Register filename and size do not match media; check original file')
    from faster_whisper import WhisperModel
    print('Loading model (first use downloads model files)...',flush=True)
    model=WhisperModel(a.model,device='cpu',compute_type='int8')
    segments,info=model.transcribe(str(a.media),language='en',beam_size=5,vad_filter=False,initial_prompt='Engineering site survey. ABB, Danfoss, Siemens, WEG, ACH580, ACS550, ACQ580, SynRM, VSD, AHU, kilowatts, amps, volts, hertz, RPM, Group 99.')
    pattern=re.compile(r'\b(?:ABB|Danfoss|Siemens|WEG|[A-Z]{2,4}\s?\d{3,4}|SynRM|VSD|AHU|motor|drive|fan|pump|torque|bearing|coupling|kilowatts?|amps?|volts?|hertz|RPM|IE[1-5]|group\s+99|obsolete|lifecycle|efficiency)\b',re.I)
    rows=[]
    for s in segments:
        hits=sorted(set(m.group(0) for m in pattern.finditer(s.text)))
        row=dict(start_seconds=round(s.start,3),end_seconds=round(s.end,3),text=s.text.strip(),engineering_terms='; '.join(hits),review_status='UNVERIFIED',avg_logprob=s.avg_logprob,no_speech_prob=s.no_speech_prob)
        rows.append(row); print(f'{s.start:.1f}–{s.end:.1f}: {s.text}',flush=True)
    digest=hashlib.sha256()
    with a.media.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): digest.update(chunk)
    dest=a.output/(a.media.stem+'_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); dest.mkdir(parents=True,exist_ok=False)
    result=dict(version='0.9.10.0',source_filename=a.media.name,source_sha256=digest.hexdigest(),session_id=register['session']['id'] if register else None,model=a.model,duration_seconds=info.duration,segments=rows)
    (dest/'transcript.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    (dest/'transcript.txt').write_text('\n'.join(f"[{r['start_seconds']:.2f}–{r['end_seconds']:.2f}] {r['text']}" for r in rows),encoding='utf-8')
    with (dest/'engineering_review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['start_seconds','end_seconds','text','engineering_terms','review_status','avg_logprob','no_speech_prob']); w.writeheader(); w.writerows(r for r in rows if r['engineering_terms'])
    print('Saved:',dest.resolve())
if __name__=='__main__': main()
