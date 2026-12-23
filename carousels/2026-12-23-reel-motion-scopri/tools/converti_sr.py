# Converts the official realesr-general-x4v3.pth (SRVGGNetCompact) to ONNX without torch, with a restricted unpickler.
import zipfile, pickle, sys, collections, numpy as np, onnx
from onnx import helper as h, numpy_helper as nh, TensorProto as T
src, dst = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src); root = [n for n in z.namelist() if n.endswith('data.pkl')][0][:-len('data.pkl')]
DT = {'FloatStorage': np.float32, 'HalfStorage': np.float16, 'LongStorage': np.int64}
class S:  # storage type marker
    def __init__(s, n): s.n = n
def rebuild(st, off, size, stride, *a):
    return np.lib.stride_tricks.as_strided(st[off:], size, [x * st.itemsize for x in stride]).copy()
class U(pickle.Unpickler):
    def find_class(s, m, n):
        if (m, n) == ('collections', 'OrderedDict'): return collections.OrderedDict
        if m == 'torch._utils' and n == '_rebuild_tensor_v2': return rebuild
        if m == 'torch' and n in DT: return S(n)
        raise pickle.UnpicklingError(f'blocked {m}.{n}')
    def persistent_load(s, p):
        _, t, key, _, _ = p
        return np.frombuffer(z.read(f'{root}data/{key}'), dtype=DT[t.n])
sd = U(z.open(root + 'data.pkl')).load(); sd = sd.get('params', sd)
ks = sorted({int(k.split('.')[1]) for k in sd}); nodes, init, x = [], [], 'x'
for i in ks:
    w = sd[f'body.{i}.weight'].astype(np.float32); init.append(nh.from_array(w if w.ndim == 4 else w.reshape(-1, 1, 1), f'w{i}'))
    if w.ndim == 4:
        init.append(nh.from_array(sd[f'body.{i}.bias'].astype(np.float32), f'b{i}'))
        nodes.append(h.make_node('Conv', [x, f'w{i}', f'b{i}'], [f'o{i}'], pads=[1]*4, kernel_shape=[3, 3]))
    else: nodes.append(h.make_node('PRelu', [x, f'w{i}'], [f'o{i}']))
    x = f'o{i}'
nodes.append(h.make_node('DepthToSpace', [x], ['ps'], blocksize=4, mode='CRD'))
init.append(nh.from_array(np.array([1, 1, 4, 4], np.float32), 'sc'))
nodes.append(h.make_node('Resize', ['x', '', 'sc'], ['up'], mode='nearest', nearest_mode='floor', coordinate_transformation_mode='asymmetric'))
nodes.append(h.make_node('Add', ['ps', 'up'], ['y']))
g = h.make_graph(nodes, 'sr', [h.make_tensor_value_info('x', T.FLOAT, [1, 3, 'h', 'w'])], [h.make_tensor_value_info('y', T.FLOAT, [1, 3, 'H', 'W'])], init)
m = h.make_model(g, opset_imports=[h.make_opsetid('', 17)]); m.ir_version = 9; onnx.checker.check_model(m); onnx.save(m, dst); print('ok', len(ks))
