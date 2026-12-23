import sys,subprocess,os,cv2
cv2.setNumThreads(1)
import film as F
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','t_'+o],stdin=subprocess.PIPE)
S=F.Film()
for i in range(a,b): p.stdin.write(S.frame(i,3).tobytes())
p.stdin.close(); assert p.wait()==0; os.rename('t_'+o,o)
