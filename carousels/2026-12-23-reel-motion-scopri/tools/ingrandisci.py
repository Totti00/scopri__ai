# ingrandisci.py in.png out.png [width]  : 4x super-resolution (tiles) then Lanczos to the wanted width
import sys, time, numpy as np, onnxruntime as ort
from PIL import Image
M = '/tmp/claude-0/s/338458521755/scratchpad/motion/v2/modelli/sr_x4.onnx'
so = ort.SessionOptions(); so.intra_op_num_threads = 4; s = ort.InferenceSession(M, so, providers=['CPUExecutionProvider'])
im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im, np.float32).transpose(2, 0, 1)[None] / 255
H, W = a.shape[2:]; P, TS = 12, 384; out = np.zeros((3, H*4, W*4), np.float32); t = time.time()
for y in range(0, H, TS):
    for x in range(0, W, TS):
        y0, x0, y1, x1 = max(0, y-P), max(0, x-P), min(H, y+TS+P), min(W, x+TS+P)
        r = s.run(None, {'x': a[:, :, y0:y1, x0:x1]})[0][0]; ye, xe = min(H, y+TS), min(W, x+TS)
        out[:, y*4:ye*4, x*4:xe*4] = r[:, (y-y0)*4:(ye-y0)*4, (x-x0)*4:(xe-x0)*4]
o = Image.fromarray((out.clip(0, 1).transpose(1, 2, 0) * 255 + .5).astype(np.uint8))
w = int(sys.argv[3]) if len(sys.argv) > 3 else W*4; o = o.resize((w, round(H*w/W)), Image.LANCZOS) if w != W*4 else o
o.save(sys.argv[2]); print(o.size, f'{time.time()-t:.0f}s')
