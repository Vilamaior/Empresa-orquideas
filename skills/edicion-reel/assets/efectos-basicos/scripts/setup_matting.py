#!/usr/bin/env python3
"""Descarga UNA VEZ lo que hace falta para el recorte de fondo (RobustVideoMatting, resnet50, onnxruntime en CPU)
que usan phone-mockup, chart-grow, orbit y palabra-detras-cabeza. Nada de esto se instala solo: se pide explicito
en la Fase B (02-diagnostico-entorno.md) y solo si la alumna eligio alguno de esos 4 efectos.

  PY setup_matting.py              instala scipy + onnxruntime (pip) y descarga el modelo (~105 MB, una vez)
  PY setup_matting.py --check      solo dice que falta, no instala ni descarga nada
"""
import os
import subprocess
import sys
import urllib.request

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxenv  # noqa: E402

RVM_MODEL = 'rvm_resnet50_fp32.onnx'
RVM_URL = 'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/' + RVM_MODEL


def libs_ok():
    r = subprocess.run([sys.executable, '-c', 'import scipy.ndimage, onnxruntime, numpy'], **fxenv.TEXT)
    return r.returncode == 0


def model_path():
    return os.path.join(fxenv.models_dir(), RVM_MODEL)


def main():
    fxenv.utf8_stdio()
    check_only = '--check' in sys.argv
    ok_libs = libs_ok()
    ok_model = os.path.isfile(model_path())
    print(f'scipy + onnxruntime + numpy: {"OK" if ok_libs else "FALTAN"}')
    print(f'modelo ({RVM_MODEL}): {"OK " + model_path() if ok_model else "FALTA (se descarga aqui: " + model_path() + ")"}')
    if check_only or (ok_libs and ok_model):
        return
    if not ok_libs:
        print('instalando scipy + onnxruntime (pip, una vez)...', flush=True)
        r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'scipy', 'onnxruntime'])
        if r.returncode != 0:
            sys.exit('no se pudo instalar scipy/onnxruntime con pip. Instalalos a mano e intenta otra vez.')
    if not ok_model:
        print(f'descargando el modelo de recorte (~105 MB, una vez) desde {RVM_URL} ...', flush=True)
        tmp = model_path() + '.part'
        urllib.request.urlretrieve(RVM_URL, tmp)
        os.replace(tmp, model_path())
    print('listo: el recorte de fondo ya puede usarse.')


if __name__ == '__main__':
    main()
