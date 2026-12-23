# ritaglia.py in out.png [--size 1200] : cut-out with ISNet (Apache-2.0 weights from rembg releases), returns RGBA with clean soft alpha
import sys, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
M='/tmp/claude-0/s/338458521755/scratchpad/motion/v2/modelli/isnet-general-use.onnx'
im=Image.open(sys.argv[1])
if im.mode in('RGBA','LA') and np.asarray(im.convert('RGBA'))[...,3].min()<20: im.convert('RGBA').save(sys.argv[2]); print('already transparent'); sys.exit()
im=im.convert('RGB'); a=np.asarray(im.resize((1024,1024),Image.BILINEAR),np.float32); a=a/max(a.max(),1e-6)-.5
s=ort.InferenceSession(M,providers=['CPUExecutionProvider']); m=s.run(None,{s.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0][0,0]
m=((m-m.min())/(m.max()-m.min())*255).astype(np.uint8); m=Image.fromarray(m).resize(im.size,Image.LANCZOS)
o=im.convert('RGBA'); o.putalpha(m); o.save(sys.argv[2]); print(im.size)
