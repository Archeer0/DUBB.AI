# Prueba de OmniVoice: python tts_omnivoice.py referencia.wav carpeta_salida tomas "frase1" ["frase2" ...]
# La transcripción de la referencia se lee de referencia.txt
import sys, time, os, functools, soundfile as sf, torch, torchaudio
# El backend sox de torchaudio se rompe con la libsox de Arch: leer con soundfile
torchaudio.load = functools.partial(torchaudio.load, backend="soundfile")
from omnivoice import OmniVoice

ref, outdir, n, texts = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
os.makedirs(outdir, exist_ok=True)
t = time.time()
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
prompt = model.create_voice_clone_prompt(ref_audio=ref, ref_text=open(ref.rsplit(".", 1)[0] + ".txt").read())
print(f"Carga del modelo: {time.time() - t:.0f} s", flush=True)
for f, text in enumerate(texts, 1):
    for i in range(1, n + 1):
        t = time.time()
        out = f"{outdir}/frase{f}_toma{i}.wav"
        sf.write(out, model.generate(text=text, language="es", voice_clone_prompt=prompt)[0], 24000)
        print(f"{time.time() - t:.0f} s -> {out}", flush=True)
