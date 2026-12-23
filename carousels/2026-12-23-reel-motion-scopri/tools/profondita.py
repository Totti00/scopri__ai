# profondita.py in.png out_depth.png : Depth Anything V2 small (onnx) -> 8-bit depth (255 = near), same aspect
import sys, numpy as np, onnxruntime as ort
from PIL import Image
M='/tmp/claude-0/s/338458521755/scratchpad/motion/v2/modelli/depth_v2_small.onnx'
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size; h=1036; w=round(W/H*h/14)*14
a=(np.asarray(im.resize((w,h),Image.BICUBIC),np.float32)/255-[.485,.456,.406])/[.229,.224,.225]
s=ort.InferenceSession(M,providers=['CPUExecutionProvider']); d=s.run(None,{s.get_inputs()[0].name:a.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze()
lo,hi=np.percentile(d,1),np.percentile(d,99.5); d=((d-lo)/(hi-lo)).clip(0,1)
Image.fromarray((d*65535).astype(np.uint16)).save(sys.argv[2].replace('.png','-16.png'))
Image.fromarray((d*255).astype(np.uint8)).resize((1080,round(1080*H/W)),Image.BICUBIC).save(sys.argv[2]); print(d.shape)
