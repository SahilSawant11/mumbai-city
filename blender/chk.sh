cd /Users/sahil/mumbai-city && python3 -I -c "
import re;s=open(__import__('os').environ.get('PG','index.html')).read();open('blender/preview/chk.js','w').write(re.findall(r'<script>(\{.*?\})</script>',s,re.S)[0])" && node --check blender/preview/chk.js && echo OK
