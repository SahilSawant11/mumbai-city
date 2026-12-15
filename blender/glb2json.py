import json,struct,base64,sys
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=20+n;m=struct.unpack('<I',b[o:o+4])[0];j['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(b[o+8:o+8+m]).decode();json.dump(j,open(sys.argv[2],'w'),separators=(',',':'))
