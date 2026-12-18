"""Conversão da mídia para JPEG na resolução do painel."""
import io
import select
import subprocess

from PIL import Image, ImageDraw


def encode(image):
    out = io.BytesIO()
    image.save(out, 'JPEG', quality=80, subsampling=2)
    return out.getvalue()


def frames(path, w, h, fps, *, stop=None):
    if path is None:
        img = Image.new('RGB', (w, h), '#101424')
        draw = ImageDraw.Draw(img)
        for i, color in enumerate(['#985aff', '#16dabc', '#ffb348']):
            draw.rectangle((i*w//3, h//3, (i+1)*w//3-1, 2*h//3), fill=color)
        draw.polygon([(w//2,h//10),(w*2//5,h//4),(w*3//5,h//4)], fill='white')
        yield encode(img)
        return
    if not path.is_file():
        raise ValueError(f'Arquivo não encontrado: {path}')
    vf = (f'fps={fps}:round=up,scale={w}:{h}:force_original_aspect_ratio=decrease,'
          f'pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1')
    args = ['ffmpeg','-nostdin','-loglevel','error','-stream_loop','-1',
            '-i',str(path.resolve()),'-an','-vf',vf,'-pix_fmt','rgb24',
            '-f','rawvideo','pipe:1']
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        try:
            while True:
                raw = bytearray()
                while len(raw) < w*h*3:
                    if stop and stop.is_set():
                        return
                    if not select.select([proc.stdout], [], [], .15)[0]:
                        continue
                    block = proc.stdout.read1(w*h*3 - len(raw))
                    if not block:
                        raise ValueError('FFmpeg interrompido. Verifique o arquivo.')
                    raw.extend(block)
                yield encode(Image.frombytes('RGB', (w,h), bytes(raw)))
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                proc.kill()
