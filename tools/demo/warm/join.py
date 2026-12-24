# 接上两个近景：俯拍 → 背影 → 脚踝 → 盐化开 → 回到俯拍
import cv2,subprocess
W,H=720,1280
p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 30 -i - -i a.wav -map 0:v -map 1:a -c:v libx264 -crf 22 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -shortest -movflags +faststart tmp_g.mp4'.split(),stdin=subprocess.PIPE); n=0
for f,a,b in(('v.mp4',0,645),('P.mp4',0,108),('A.mp4',0,78),('B.mp4',0,91),('v.mp4',663,855)):
    c=cv2.VideoCapture(f); i=0
    while i<b:
        ok,x=c.read(); assert ok,(f,i)
        if i>=a: p.stdin.write(x.tobytes()); n+=1
        i+=1
p.stdin.close(); assert p.wait()==0; import os; os.rename('tmp_g.mp4','g.mp4'); print(n,n/30)
