"""Evening, original piano miniature in G, 3/4 at 60 bpm. Python + NumPy."""
from pathlib import Path
import wave
import numpy as np

rate = 32000
rng = np.random.default_rng(241109)
# Bass, broken chord, then melody as (eighth-note offset, MIDI pitch).
score = [
    (43, 50, 59, [(1, 71), (3, 74), (4, 76)]),
    (42, 50, 57, [(0, 74), (4, 69)]),
    (40, 47, 55, [(0, 67), (2, 71), (5, 74)]),
    (38, 45, 54, [(0, 69)]),
    (36, 43, 52, [(1, 64), (3, 67), (4, 71)]),
    (35, 43, 50, [(0, 69), (2, 67), (4, 62)]),
    (33, 40, 55, [(0, 64), (3, 67), (5, 69)]),
    (38, 45, 54, [(0, 66), (4, 62)]),
    (43, 50, 59, [(1, 71), (3, 74), (4, 79)]),
    (42, 50, 57, [(0, 78), (3, 74), (5, 69)]),
    (40, 47, 55, [(0, 71), (2, 74), (3, 76)]),
    (35, 42, 54, [(0, 74), (4, 71)]),
    (36, 43, 52, [(0, 69), (2, 67), (4, 64)]),
    (35, 43, 50, [(1, 62), (3, 67), (5, 71)]),
    (33, 40, 55, [(0, 69), (3, 64)]),
    (38, 45, 54, [(0, 67), (2, 66), (4, 69)]),
]
frames = 3 * len(score) * rate
mix = np.zeros((frames, 2))


def place(start, signal, pan):
    i = round(rate * start) % frames
    stereo = signal[:, None] * np.sqrt([1-pan, 1+pan])
    n = min(len(signal), frames-i)
    mix[i:i+n] += stereo[:n]
    mix[:len(signal)-n] += stereo[n:]


def piano(start, key, velocity, pedal):
    f = 440 * 2**((key-69)/12)
    t = np.arange(round((pedal+1.2)*rate))/rate
    # Felt hammer, stiff string partials and a softly beating unison.
    voice = np.zeros_like(t)
    for k, gain in enumerate((1, .50, .24, .105, .059, .026, .012, .008), 1):
        phase = 2*np.pi*f*k*np.sqrt(1+.00013*k*k)*t
        decay = np.exp(-t*(.59+.0021*f+.23*(k-1)))
        voice += gain*decay*(.64*np.sin(phase)+.36*np.sin(phase*1.00125))
    tap = np.convolve(rng.normal(size=len(t)), np.ones(19)/19, mode='same')
    voice += .36*tap*np.exp(-t*43)
    voice *= (1-np.exp(-t*195))*np.exp(-10*np.maximum(t-pedal, 0))
    place(start+rng.normal(0,.012), voice*velocity*rng.uniform(.92,1.06), (key-56)*.014)


for bar, (bass, fifth, third, tune) in enumerate(score):
    start = bar*3+.075
    piano(start, bass, .38, 2.8)
    piano(start+.527, fifth, .245, 2.28)
    piano(start+1.03, third, .27, 1.79)
    if bar%4 in (0, 2):
        piano(start+2.04, fifth+12, .16, .81)
    for i, (beat, key) in enumerate(tune):
        stop = tune[i+1][0] if i+1 < len(tune) else 6
        piano(start+beat*.5, key, .53 if i==0 else .435, (stop-beat)*.5+.42)
    t = np.arange(5*rate)/rate
    for key, pan in ((fifth, -.59), (third, .59)):
        phase = 2*np.pi*440*2**((key-69)/12)*t
        pad = np.sin(np.pi*t/5)**2*(np.sin(.998*phase)+np.sin(1.002*phase))
        place(start-.86, pad*.039, pan)

# Circular room convolution preserves every previous phrase across the loop seam.
time = np.arange(2*rate)/rate
for channel in mix.T:
    ir = rng.normal(size=len(time))*np.exp(-4*time)*(time>.028)
    ir = np.convolve(ir, np.ones(8)/8, mode='same')
    ir *= .23/np.linalg.norm(ir)
    channel += np.fft.irfft(np.fft.rfft(channel)*np.fft.rfft(ir, frames))

pcm = np.rint(mix*(32767*10**(-5/20)/np.max(np.abs(mix)))).astype('<i2')
step = np.abs(pcm[0].astype(int)-pcm[-1])
assert np.all(step < np.percentile(np.abs(np.diff(pcm,axis=0)),95,axis=0))
assert np.abs(pcm).max() < 32767*10**(-2/20)
path = Path(__file__).resolve().parents[2]/'Assets/Resources/Evening.wav'
path.parent.mkdir(exist_ok=True)
with wave.open(str(path), 'wb') as out:
    out.setparams((2,2,rate,frames,'NONE','not compressed'))
    out.writeframes(pcm.tobytes())
print('Seconds',frames/rate,'seam delta',step,'RMS dBFS',20*np.log10(np.mean((pcm/32768)**2)**.5))
