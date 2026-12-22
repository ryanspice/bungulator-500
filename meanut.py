"""Build Meanut's original indexed sprite poses for GPUI and both web views."""
from pathlib import Path
import json
palette=[0,0x210f32,0x9a412c,0xd87931,0xffb837,0xffdf78,0xfff6ca,0xffffff,0xff315f,0x9c174c,0xff94a1,0x16bcac,0x79ffe8,0x623049,0xff9e15,0xf852ce]
def pose(mood,f):
 beat=f
 f=beat%8
 kiss=mood=='win' and 6<=beat<=20
 grid=[[0]*44 for _ in range(76)]
 swing=[-2,-1,0,1,2,1,0,-1][f]
 rise=[1,0,-1,0,1,0,-1,0][f]
 if mood=='win':rise-=2
 if kiss:
  swing=[0,-1,-1,-2,-2,-2,-2,-1,0,1,1,1,1,1,2][beat-6]
  rise=[-3,-2,-1,0,0,-1,-2,-3,-3,-3,-2,-2,-1,-1,-1][beat-6]
 def box(x,y,w,h,c):
  for j in range(max(0,y),min(76,y+h)):
   for i in range(max(0,x),min(44,x+w)):grid[j][i]=c
 def dot(x,y,r,c):
  for j in range(-r,r+1):
   a=round((r*r-j*j)**.5)
   box(x-a,y+j,2*a+1,1,c)
 def line(a,b,c,r=0):
  x,y=a;u,v=b;n=max(abs(x-u),abs(y-v),1)
  for i in range(n+1):dot(x+round((u-x)*i/n),y+round((v-y)*i/n),r,c)
 x=21+swing;y=rise+5
 # Long swept auburn waves, behind both gloves and arms.
 for j in range(30):
  b=y+6+j
  a=x+round(swing*j/20)+[0,1,1,0,-1,-1][(j//2+f//2)%6]
  w=min(14,8+j,6+(30-j))
  box(a-w,b,2*w+1,1,1)
  box(a-w+1,b,2*w-1,1,13)
  for side in [-1,1]:
   box(a+side*(w-3)-1,b,3,1,2)
   if (j+side*f)%13<5:box(a+side*(w-3),b,1,1,3)
 # Stage wardrobe: tropical two-piece, team uniform and gold finale.
 hip=21-swing
 trim,cloth,glint=(9,14,6) if mood=='win' else (13,11,12) if mood=='dance' else (9,8,10)
 # Hands by mood: races, jumps, cheers, stretches and waves each move the arms differently.
 def hand(side):
  if mood in ('win','jump'):return (21+side*17,y+7+side*swing*3)
  if mood=='cheer':return (21+side*17,y+10-side*swing*4)
  if mood=='stretch':return (x+side*10+rise,y+2+side*swing)
  if mood=='wave':return (x+16+[0,2,3,2,0,-1,-2,-1][f],y+8+side*swing*2) if side==1 else (x-11,y+35)
  if mood=='shock':return (x+side*13,y+19)
  return (21+side*17,y+26+side*swing*5)
 def elbow(side):
  if mood in ('win','jump','cheer'):return (21+side*16,y+22)
  if mood=='stretch':return (x+side*13,y+15)
  if mood=='wave':return (x+15,y+20) if side==1 else (x-15,y+30)
  return (21+side*16,y+34)
 box(7,74,30,1,13)
 for side in (-1,1):
  kick=max(0,side*swing)
  foot=(21+side*(8+3*kick),70-4*kick)
  knee=(hip+side*6+swing,57+rise-kick)
  for radius,col in [(4,1),(3,3),(2,5)]:
   line((hip+side*4,y+42),knee,col,radius-1)
   line(knee,foot,col,radius-1)
  u,v=foot
  line((u-side,v-7),foot,1,3);line((u-side,v-7),foot,cloth,2)
  box(u-3,v-8,6,2,7);box(u-4,v-2,9,6,1);box(u-3,v-1,7,3,cloth);box(u-3,v+2,7,1,7)
  fist=hand(side)
  if kiss and side==-1:continue
  for radius,col in [(2,1),(1,5)]:
   line((x+side*7,y+25),elbow(side),col,radius);line(elbow(side),fist,col,radius)
  u,v=fist
  dot(u,v,4,1);dot(u,v,3,7);box(u-2,v+2,5,1,12);box(u-1,v-2,1,2,10)
 # double-lobed shell
 widths=[4,7,9,10,11,12,12,13,13,13,13,13,12,12,11,10,9,9,9,10,11,11,11,11,11,10,10,9,8,6,4]
 for j,w in enumerate(widths):
  b=y+5+j
  box(x-w,b,2*w+1,1,1)
  if 0<j<30:
   box(x-w+1,b,2*w-1,1,2);box(x-w+2,b,2*w-4,1,3)
   box(x-w+2,b,2*w-6,1,4);box(x-w+3,b,2*w-9,1,5)
   if j<6 or j>17:
    for a in range(-w+3,w-4):
     if (a+j)%7==0 or (a-j)%7==0:box(x+a,b,1,1,4)
 # Tapered waist, swaying hips and contrasting halter straps.
 # Slimmer waist-to-hip taper: curved, but no wider than the shell shoulders.
 for j,w in enumerate([6,9,10,11,11,11,10,9,8,7,6,6,6,6,7,8,9,9,9,8,7,6,5,3]):
  b=y+22+j;a=round(x+(hip-x)*j/23)
  for dx in range(-w,w+1):
   c=5 if dx<2 else 4 if dx<w-2 else 3
   if j<5 and abs(abs(dx)-5)<=1:c=cloth
   if 4<=j<=9 and j>=4+max(0,3-abs(dx)):
    c=trim if j>=9 or dx%9==0 else glint if j==5 or j==6 and dx<0 else cloth
   # High-cut suit with a narrow contrast edge and rounded shell shading.
   if j>=16:
    if abs(dx)>w-3:c=3
    if abs(dx)<=max(2,9-2*(j-16)):c=glint if j==16 else trim if j==17 else cloth
    elif j in (18,19) and dx<0:c=6
   if abs(dx)==w:c=1
   box(a+dx,b,1,1,c)
 if mood!='dance':
  for a in range(-10,11):
   drop=(a+11)%4//2
   box(hip+a,y+40,1,6+drop,1)
   box(hip+a,y+40,1,4+drop,trim if a%4==0 else cloth)
   box(hip+a,y+44+drop,1,1,glint)
  box(hip-8,y+39,17,1,7)
 box(x-6,y+22,13,2,1);box(x-5,y+22,11,1,cloth)
 dot(x,y+23,1,7)
 if mood in ('win','jump','cheer','stretch') or (mood=='wave' and side==1):
  for side in (-1,1):
   if kiss and side==-1:continue
   if mood=='wave' and side==-1:continue
   u,v=hand(side)
   for j in range(8):
    dot(u+[0,3,4,3,0,-3,-4,-3][j],v+[-4,-3,0,3,4,3,0,-3][j],2,[cloth,glint,7,trim][(j+f)%4])
   dot(u,v,3,cloth);dot(u-1,v-1,1,7)
 for side in (-1,1):
  u=x+side*5;v=y+14
  box(u-2,y+18,5,2,10)
  if mood=='win':
   box(u-3,v-2,7,3,8);box(u-2,v-3,2,1,8);box(u+1,v-3,2,1,8);box(u-2,v+1,5,1,8);box(u-1,v+2,3,1,8);box(u-2,v-2,1,1,7)
  elif mood=='jump' or (mood=='dance' and f==6):
   line((u-2,v),(u,v-2),1);line((u,v-2),(u+2,v),1);box(u-1,v-1,3,1,1)
  else:
   dot(u,v,3,7);box(u-1,v-2,4,5,1);box(u,v-2,1,2,7)
   box(u-2,v-3,5,1,1);box(u+side*3,v-4,1,2,1)
   box(u+side*2,v-4,1,2,1);box(u+side*4,v-3,1,1,1)
   box(u,v+1,2,1,11);box(u+1,v,1,1,12)
   if mood=='race':line((u-side*2,v-2),(u+side*3,v-5),1,1)
 if mood=='shock':
  dot(x,y+20,2,1);box(x-1,y+21,3,1,8)
  box(x+12,y+3,2,6,7);box(x+12,y+10,2,2,7)
 else:
  box(x-3,y+19,7,2,1);box(x-2,y+21,5,1,1);box(x-1,y+20,3,2,8)
 # Embossed shell diamonds on forehead, cheeks and waist.
 for j in range(3):
  for a in [-7,-1,5]:
   box(x+a+j,y+7+j,1,1,3);box(x+a+4-j,y+7+j,1,1,4)
 for side in [-1,1]:
  for j in range(5):
   box(x+side*(10-abs(j-2)),y+15+j,1,1,3)
   box(x+side*(9-abs(j-2)),y+15+j,1,1,6)
   box(round((x+hip)/2)+side*(4-abs(j-2)),y+33+j,1,1,3)
 if kiss and 8<=beat<=15:
  for side in [-1,1]:
   u=x+side*5
   box(u-3,y+11,7,6,5)
   line((u-2,y+14),(u,y+15),1);line((u,y+15),(u+2,y+14),1)
   box(u+side*3,y+13,1,2,1)
  box(x-4,y+19,9,3,5)
  box(x-2,y+19,5,2,9);box(x-1,y+18,3,1,8);box(x-1,y+21,3,1,8)
 if kiss:
  # Lead with the elbow, touch the lips, turn the glove palm-up and release.
  dx,dy=[(-16,10),(-13,16),(-8,21),(-4,22),(-2,21),(-2,21),(-4,23),(-8,24),(-12,25),(-15,25),(-16,24),(-16,23),(-16,21),(-16,17),(-16,12)][beat-6]
  u,v=x+dx,y+dy
  elbow=(x-12,y+30-abs(13-beat))
  for radius,c in [(2,1),(1,5)]:
   line((x-7,y+26),elbow,c,radius);line(elbow,(u,v),c,radius)
  if 12<=beat<=18:
   box(u-5,v-1,10,4,1);box(u-4,v,8,2,7);box(u-2,v+1,6,1,12)
   line((u+2,v),(u+4,v-2),7)
  else:
   dot(u,v,4,1);dot(u,v,3,7);box(u-2,v+2,5,1,12)
   for a in [-2,0,2]:box(u+a,v-3,1,2,10)
 # oversized raspberry bow
 for side in (-1,1):
  u=x-4+side*5;v=y+4+side*(swing//2)
  box(u-3,v-3,7,8,1);box(u-4,v-2,9,6,1);box(u-3,v-2,7,5,8)
  box(u-2,v-2,3,1,10);box(u-2,v+2,5,1,9)
 dot(x-4,y+5,3,1);dot(x-4,y+5,2,8);box(x-5,y+4,2,1,7)
 for i in (0,1):
  u,v=(37,9) if i else (5,6)
  if (f//2+i)%2:
   box(u-2,v,5,1,6);box(u,v-2,1,5,6)
 # A tiny eighth note bounces on the offbeat.
 if f%2 or f==6:
  a,b=(36,15-f) if f<4 else (3,16-f)
  box(a,b,2,2,12);box(a+1,b-3,1,4,12);box(a+2,b-3,2,1,12)
 if mood=='win' and 12<=beat<=20:
  # Hand-drawn lipstick stamp, then a heart and a four-point sparkle.
  lip=['...11...11...','..188111881..','.18a88888881.','18a8999998881','1991111111991','.19888888a91.','..1988aaa91..','...1999991...','....11111....']
  heart=['..11...11..','.1881.1881.','18aa8188881','18a88888881','18888888891','.188888891.','..1888891..','...18891...','....191....','.....1.....']
  u,v,size=[(15,24,6),(13,22,10),(12,20,15),(14,18,22),(17,17,29),(18,16,26),(15,13,17),(12,10,10),(10,8,5)][beat-12]
  stamp=lip if beat<18 else heart
  height=round(size*len(stamp)/len(stamp[0]))
  for j in range(height):
   for i in range(size):
    c=stamp[j*len(stamp)//height][i*len(stamp[0])//size]
    if c!='.':box(u+i-size//2,v+j-height//2,1,1,int(c,16))
  for a,b in [(u+size//2+2,v-5),(u-size//2-1,v+4),(u+3,v+height//2+2)]:
   r=1+beat%2
   box(a-r,b,2*r+1,1,6);box(a,b-r,1,2*r+1,7)
 return [''.join(format(c,'x') for c in row) for row in grid]
Path('meanut.json').write_text(json.dumps(dict(palette=palette,poses={m:[pose(m,i) for i in range(24 if m=="win" else 8)] for m in ('dance','race','shock','jump','wave','cheer','stretch','win')}),separators=(',',':')))
