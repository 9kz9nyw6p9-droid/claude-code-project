import whisper,sys
m=whisper.load_model('small')
for n in sys.argv[1:]:
    r=m.transcribe(f'au/{n}.wav',language='ar',fp16=False,condition_on_previous_text=False)
    print('##',n)
    for s in r['segments']: print(f"{s['start']:.1f}-{s['end']:.1f} {s['text']} [{s['no_speech_prob']:.2f}]")
