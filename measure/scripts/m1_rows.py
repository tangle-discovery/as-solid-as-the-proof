"""m1: writes measure/m1.csv. Each row: id,name,value,err,source,frame,scale,px_target,px_scale,note"""
import csv,os
R=[]
T='https://content.spacex.com/cms-assets/assets/V3_%s_MOBILE.mp4'
S,B,F=(T%x for x in('SHIP','BOOSTER','FS'))
r='SpaceX RENDER, not a photo. '
hs='hull 9.0 m = 139.1 px at axis (15.46 px/m), camera level at row 500, 177 m away'
hb='hull 9.0 m = 102.4 px at axis (11.38 px/m), camera level at row 500, 240 m away'
def a(*x): R.append(x)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'m1_values.py')).read())
R.sort(key=lambda x:(int(''.join(c for c in x[0].split('.')[0] if c.isdigit())),x[0]))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','m1.csv'),'w',newline='') as f:
    w=csv.writer(f);w.writerow('id,name,value_m,err_m,image_or_video,frame_or_time,scale_reference,px_target,px_scale,method_note'.split(','));w.writerows(R)
print(len(R),'rows',len({''.join(c for c in x[0] if c.isdigit()) for x in R if x[2]!=''}),'targets')
