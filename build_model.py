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
  k=len(v);v.extend([(x+u,y+w,z+t) for u,w,t in pts]);n.extend([norm]*4);idx.extend([k,k+2,k+1,k,k+3,k+2])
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
# Hollow chamber, not a solid cabinet; approximate geometry in metres.
box('Rear cabinet',(0,.682,-.31),(.744,1.192,1.03),0)
box('Top cover',(0,1.289,-.02),(.75,.022,1.61),1)
box('Lower cabinet',(0,.283,.497),(.744,.394,.62),0)
box('Upper cabinet',(0,1.205,.497),(.744,.146,.62),0)
box('Left cabinet wall',(-.35,.81,.497),(.044,.66,.62),0)
box('Right cabinet wall',(.35,.81,.497),(.044,.66,.62),0)
box('Lower front panel',(0,.283,.793),(.75,.394,.026),1)
box('Blue control fascia',(0,1.195,.807),(.7,.142,.014),2)
box('Control screen bezel',(.243,1.192,.820),(.168,.105,.018),3)
box('Control screen',(.243,1.193,.832),(.144,.082,.006),7)
for k,w in enumerate([.24,.19,.12]):box('Control label',(-.16,1.226-k*.024,.816),(w,.009,.004),1)
# Cylinder interior, rear wall and front trim.
ring('Chamber wall',(0,.81,.493),.321,.300,.606,4)
ring('Chamber rear',(0,.81,.194),.300,.00001,.012,3)
ring('Fixed chamber rim',(0,.81,.803),.339,.299,.025,4)
for yy in [.58,1.04]:box('Fixed hinge',(-.337,yy,.821),(.03,.055,.036),4)
def group(name,children,translation=None):
 d={'name':name,'children':children}
 if translation is not None:d['translation']=translation
 nodes.append(d);return len(nodes)-1
# Ten trays; the middle tray can slide out after the door opens.
tray=None; grouped=set()
for i in range(10):
 yy=.603+i*.046
 start=len(nodes)
 w=.405
 box('Tray %02d base'%(i+1),(0,yy,.490),(w,.009,.590),4)
 box('Tray %02d front lip'%(i+1),(0,yy+.014,.785),(w,.022,.014),4)
 box('Tray %02d left lip'%(i+1),(-w/2+.006,yy+.013,.490),(.012,.020,.590),4)
 box('Tray %02d right lip'%(i+1),(w/2-.006,yy+.013,.490),(.012,.020,.590),4)
 if i==4:
  children=list(range(start,len(nodes)));grouped.update(children);tray=group('Sliding tray 05',children,[0,0,0])
start=len(nodes)
ring('Blue door frame',(0,.81,.837),.333,.274,.044,2)
ring('Steel rim',(0,.81,.856),.281,.271,.012,4)
ring('Window',(0,.81,.852),.274,.00001,.004,5)
for yy in [.58,1.04]:
 box('Door hinge',(-.327,yy,.837),(.030,.044,.030),4)
 box('Latch',(.317,yy,.838),(.032,.075,.018),4)
 box('Handle',(.303,yy,.864),(.084,.019,.022),6)
door_children=list(range(start,len(nodes)));grouped.update(door_children)
offset=group('Door offset',door_children,[.333,-.81,-.837]);grouped.add(offset)
door=group('Door hinge pivot',[offset],[-.333,.81,.837])
box('Lower panel seam',(0,.435,.805),(.72,.004,.004),4)
for side in [-1,1]:
 for i in range(12):
  for j in range(7):
   box('Side vent',(side*.375,.22+i*.048,-.60+j*.17),(.004,.025,.11),3)
for i in range(12):box('Rear vent',(0,.22+i*.035,-.828),(.4,.014,.008),3)
for x in [-.29,.29]:
 for z in [-.68,.67]:
  box('Caster bracket',(x,.075,z),(.07,.03,.07),4);box('Caster',(x,.037,z),(.032,.068,.068),6)
# Animation: closed (0s), door open (1s), tray pulled out (2s).
def animation_acc(rows,kind):
 while len(binary)%4:binary.append(0)
 offset=len(binary)
 flat=rows if kind=='SCALAR' else [v for row in rows for v in row]
 binary.extend(struct.pack('<'+'f'*len(flat),*flat))
 view=len(views);views.append({'buffer':0,'byteOffset':offset,'byteLength':len(binary)-offset})
 a={'bufferView':view,'componentType':5126,'count':len(rows),'type':kind}
 if kind=='SCALAR':a.update(min=[min(rows)],max=[max(rows)])
 access.append(a);return len(access)-1
theta=math.radians(-105)
opened=[0,math.sin(theta/2),0,math.cos(theta/2)]
time=animation_acc([0,1,2],'SCALAR')
rotation=animation_acc([[0,0,0,1],opened,opened],'VEC4')
translation=animation_acc([[0,0,0],[0,0,0],[0,0,.43]],'VEC3')
g={'asset':{'version':'2.0','generator':'REVELDE interactive conceptual model'},'scene':0,'scenes':[{'nodes':[i for i in range(len(nodes)) if i not in grouped]}],'nodes':nodes,'meshes':meshes,'materials':materials,'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(binary)}]}
g['animations']=[{'name':'Abrir puerta y bandeja','samplers':[{'input':time,'output':rotation,'interpolation':'LINEAR'},{'input':time,'output':translation,'interpolation':'LINEAR'}],'channels':[{'sampler':0,'target':{'node':door,'path':'rotation'}},{'sampler':1,'target':{'node':tray,'path':'translation'}}]}]
binary.extend(b'\0'*((-len(binary))%4))
def write_model(filename):
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
 with open(filename,'wb') as f:
  f.write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary)));f.write(struct.pack('<I4s',len(j),b'JSON'));f.write(j);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
 print('GLB created',filename,os.path.getsize(filename))
write_model('kemolo-hl25.glb')
# Native surface tracking: real-size and compact assets, with correct physical units.
del g['animations']
root_indices=g['scenes'][0]['nodes'][:]
def write_pose(name):
 write_model('kemolo-'+name+'.glb')
 root={'name':'Scale 1 to 4','children':root_indices,'scale':[.25,.25,.25]}
 nodes.append(root);g['scenes'][0]['nodes']=[len(nodes)-1]
 write_model('kemolo-'+name+'-mini.glb')
 nodes.pop();g['scenes'][0]['nodes']=root_indices
write_pose('cerrada')
nodes[door]['rotation']=opened
write_pose('puerta')
nodes[tray]['translation']=[0,0,.43]
write_pose('bandeja')
