import cv2,subprocess,numpy as np
from film import *
p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 30 -i - -i a.wav -map 0:v -map 1:a -c:v libx264 -crf 22 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -t 21.2 -movflags +faststart f.mp4'.split(),stdin=subprocess.PIPE)
c=cv2.VideoCapture('v.mp4'); G=np.random.default_rng(2)
for i in range(int(TE*FPS)):
    ok,x=c.read(); x=x[...,::-1]
    if i/FPS>=T5: x=((frame(i/FPS)+(G.random((H,W,1),np.float32)-.5)*.014)*255+.5).clip(0,255).astype(np.uint8)
    p.stdin.write(x.tobytes())
p.stdin.close(); assert p.wait()==0
