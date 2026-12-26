import os, subprocess, concurrent.futures
total=814054531; n=80; chunk=(total+n-1)//n
url="https://huggingface.co/Zoont/faster-whisper-large-v3-turbo-int8-ct2/resolve/main/model.bin"
def get(i):
    s=i*chunk; e=min(total-1,s+chunk-1); want=e-s+1; p=f'chunks2/part{i:03d}'
    for attempt in range(12):
        if os.path.exists(p) and os.path.getsize(p)==want: return i,'ok'
        subprocess.run(['curl','-sL','--max-time','240','-r',f'{s}-{e}','-o',p,url])
        print(i,attempt,os.path.getsize(p) if os.path.exists(p) else 0,want,flush=True)
    return i,'FAIL'
with concurrent.futures.ThreadPoolExecutor(16) as ex:
    print(list(ex.map(get,range(n))))
with open('models/turbo-int8/model.bin','wb') as out:
    for i in range(n):
        out.write(open(f'chunks2/part{i:03d}','rb').read())
print(os.path.getsize('models/turbo-int8/model.bin'))
