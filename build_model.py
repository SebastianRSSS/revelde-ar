import json, math, struct, os
pos=[]; norms=[]; indices=[]; views=[]; access=[]; meshes=[]; nodes=[]; binary=bytearray()
materials=[]
for name, col, metal, rough in [('Cabinet',[.86,.88,.90,1],.18,.42),('Panel',[.96,.97,.98,1],.1,.38),('Blue',[.055,.306,.596,1],.32,.28),('Dark',[.08,.12,.16,1],.1,.48),('Steel',[.65,.71,.75,1],.8,.3),('Glass',[.26,.40,.49,.18],0,.16),('Black',[.06,.08,.10,1],.05,.7),('Display',[.12,.28,.36,1],.1,.22)]:
 m={'name':name,'pbrMetallicRoughness':{'baseColorFactor':col,'metallicFactor':metal,'roughnessFactor':rough}}
 if name=='Glass':m.update(alphaMode='BLEND',doubleSided=True)
 materials.append(m)
def acc(vals,typ,comp,target):
 while len(binary)%4: binary.append(0)
 offset=len(binary); fmt='f' if comp==5126 else 'H'
 flat=[y for x in vals for y in x] if typ=='VEC3' else vals
 binary.extend(struct.pack('<'+fmt*len(flat),*flat)); vi=len(views); views.append({'buffer':0,'byteOffset':offset,'byteLength':len(binary)-offset,'target':target})
 a={'bufferView':vi,'componentType':comp,'count':len(vals),'type':typ}
 if typ=='VEC3' and target==34962:
  a['min']=[min(x[i] for x in vals) for i in range(3)];a['max']=[max(x[i] for x in vals) for i in range(3)]
 access.append(a);return len(access)-1
def mesh(name,v,n,idx,m):
 p=acc(v,'VEC3',5126,34962);no=acc(n,'VEC3',5126,34962);ii=acc(idx,'SCALAR',5123,34963)
 meshes.append({'name':name,'primitives':[{'attributes':{'POSITION':p,'NORMAL':no},'indices':ii,'material':m}]});nodes.append({'mesh':len(meshes)-1,'name':name})
def box(name,c,d,m):
 x,y,z=c;a,b,e=[q/2 for q in d];v=[];n=[];idx=[]
 faces=[((1,0,0),[(a,-b,-e),(a,b,-e),(a,b,e),(a,-b,e)]),((-1,0,0),[(-a,-b,e),(-a,b,e),(-a,b,-e),(-a,-b,-e)]),((0,1,0),[(-a,b,-e),(-a,b,e),(a,b,e),(a,b,-e)]),((0,-1,0),[(-a,-b,e),(-a,-b,-e),(a,-b,-e),(a,-b,e)]),((0,0,1),[(-a,-b,e),(a,-b,e),(a,b,e),(-a,b,e)]),((0,0,-1),[(a,-b,-e),(-a,-b,-e),(-a,b,-e),(a,b,-e)])]
 for norm,pts in faces:
  k=len(v);v.extend([(x+u,y+w,z+t) for u,w,t in pts]);n.extend([norm]*4);idx.extend([k,k+1,k+2,k,k+2,k+3])
 mesh(name,v,n,idx,m)
def ring(name,c,r,inner,depth,m):
 x,y,z=c;v=[];n=[];idx=[];steps=64
 # front and back annular surfaces, outer and inner cylindrical walls
 for j in range(steps):
  a=2*math.pi*j/steps;b=2*math.pi*(j+1)/steps
  for kind in range(4):
   k=len(v)
   if kind==0: params=[(inner,a,depth/2),(r,a,depth/2),(r,b,depth/2),(inner,b,depth/2)];nn=[(0,0,1)]*4
   elif kind==1: params=[(r,a,-depth/2),(inner,a,-depth/2),(inner,b,-depth/2),(r,b,-depth/2)];nn=[(0,0,-1)]*4
   elif kind==2: params=[(r,a,-depth/2),(r,b,-depth/2),(r,b,depth/2),(r,a,depth/2)];nn=[(math.cos(t),math.sin(t),0) for t in [a,b,b,a]]
   else: params=[(inner,b,-depth/2),(inner,a,-depth/2),(inner,a,depth/2),(inner,b,depth/2)];nn=[(-math.cos(t),-math.sin(t),0) for t in [b,a,a,b]]
   v.extend([(x+rr*math.cos(t),y+rr*math.sin(t),z+zz) for rr,t,zz in params]);n.extend(nn);idx.extend([k,k+1,k+2,k,k+2,k+3])
 mesh(name,v,n,idx,m)
box('Main cabinet',(0,.682,-.02),(.744,1.192,1.60),0)
box('Top cover',(0,1.289,-.02),(.75,.022,1.61),1)
box('Front panel',(0,.682,.79),(.75,1.185,.026),1)
box('Blue control fascia',(0,1.195,.807),(.7,.142,.014),2)
box('Control screen bezel',(.243,1.192,.820),(.168,.105,.018),3)
box('Control screen',(.243,1.193,.832),(.144,.082,.006),7)
# stylised blue control label, no unverified official marks
for k,w in enumerate([.24,.19,.12]):box('Control label',( -.16,1.226-k*.024,.816),(w,.009,.004),1)
box('Chamber panel',(0,.806,.809),(.668,.626,.018),1)
ring('Chamber dark opening',(0,.81,.827),.278,.00001,.012,3)
ring('Blue door frame',(0,.81,.847),.310,.254,.052,2)
ring('Steel rim',(0,.81,.858),.262,.252,.016,4)
for yy in [.642,.708,.774,.840,.906,.972]:
 w=2*math.sqrt(max(.25**2-(yy-.81)**2,0))*.84
 box('Tray front',(0,yy,.843),(w,.01,.018),4)
 box('Tray shadow',(0,yy+.018,.837),(w,.025,.009),3)
ring('Window',(0,.81,.861),.252,.00001,.004,5)
for yy in [.58,1.04]:
 box('Hinge',(-.326,yy,.844),(.029,.044,.028),4)
 box('Latch',(.317,yy,.838),(.032,.075,.018),4)
 box('Handle',(.305,yy,.864),(.084,.019,.022),6)
box('Lower panel seam',(0,.435,.805),(.72,.004,.004),4)
for side in [-1,1]:
 for i in range(12):
  for j in range(7):
   box('Side vent',(side*.375,.22+i*.048,-.60+j*.17),(.004,.025,.11),3)
for i in range(12):box('Rear vent',(0,.22+i*.035,-.828),(.4,.014,.008),3)
for x in [-.29,.29]:
 for z in [-.68,.67]:
  box('Caster bracket',(x,.075,z),(.07,.03,.07),4);box('Caster',(x,.037,z),(.032,.068,.068),6)
g={'asset':{'version':'2.0','generator':'REVELDE conceptual model'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':materials,'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(binary)}]}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
binary.extend(b'\0'*((-len(binary))%4))
with open('kemolo-hl25.glb','wb') as f:
 f.write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary)));f.write(struct.pack('<I4s',len(j),b'JSON'));f.write(j);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
print('GLB created',os.path.getsize('kemolo-hl25.glb'))
