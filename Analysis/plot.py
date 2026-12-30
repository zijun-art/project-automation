"""Rebuild all motion figures from CoppeliaSim CSV exports. Run with Python 3.10+."""
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle, Arc
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parent
OUT = HERE.parent/'Figures'/'Motion'
OUT.mkdir(exist_ok=True, parents=True)
def read(path):
    return np.loadtxt(path, skiprows=1, delimiter=',')
def load(which):
    motion, cycles, wait = [read(HERE/'Data'/f'{which}-{name}.csv')
                            for name in ('motion','cycles','idle')]
    assert cycles.shape==(18,13) and motion.shape[1]==10
    assert np.isfinite(motion).all() and np.allclose(np.diff(motion[:,0]),.05)
    assert motion[0,0]==0 and motion[-1,0]==cycles[-1,9]
    assert np.allclose(np.diff(np.r_[0,cycles[:,9]]),cycles[:,10])
    assert np.allclose(wait[:,0],np.arange(5,61,5)) and np.allclose(wait[:,1]-wait[:,0],motion[-1,0])
    targets=motion[np.rint(cycles[:,8]*20).astype(int),7:]
    error=np.linalg.norm(targets-cycles[:,4:7]*1000,axis=1)
    assert error.max()<.001 and cycles[:,11].max()<1
    print(which,len(motion),'max TCP deviation (mm)',error.max())
    return motion,cycles,wait
m,f,fi=load('floor')
rm,r,ri=load('raised')
assert np.array_equal(f,read(HERE.parent/'Project'/'Reference-Run.csv'))
t=m[:,0]
q=m[:,1:7]
xyz=m[:,7:]
speed=np.diff(q,axis=0)/np.diff(t)[:,None]
limits=np.array([175,175,175,250,250,360]) # ABB ROB0109 EN p. 2, IRB 4600-40/2.55
peak=abs(speed).max(axis=0)
assert np.allclose(q[:,5]-q[:,0],90,atol=1e-6) and np.allclose(q[:,3],0)
print('peak speeds',peak,'utilisation (%)',peak/limits*100)
print('max radius (mm)',np.hypot(*xyz[:,:2].T).max())
for k in range(6):
    j=np.argmax(abs(speed[:,k]))
    print(k+1, q[:,k].min(),q[:,k].max(),t[j],t[j+1])
def window(i):
    return (t>=f[i,7]) & (t<=f[i,9])
a=window(0)
dt=t[a]-f[0,7]
assert np.allclose(dt,t[window(9)]-f[9,7])
navy,green,red,ink,muted='#184884','#007D72','#BF501D','#142C43','#40586D'
colors=[navy,'#CB550B','#7254AC','#667785',green,'#AC3261']
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':ink,
    'axes.labelcolor':ink,'axes.edgecolor':'#9CACBA','axes.spines.top':False,
    'axes.spines.right':False,'xtick.color':muted,'ytick.color':muted,
    'axes.axisbelow':True,'axes.grid':True,'grid.color':'#D9E2E7','grid.linewidth':.65,
    'legend.frameon':False,'lines.linewidth':2.4,'axes.labelsize':13,'axes.labelpad':6,
    'legend.fontsize':12,'legend.handlelength':2.1,'legend.columnspacing':1.6})
def frame(title,height=4.5,top=.76):
    fig,ax=plt.subplots(figsize=(10,height))
    fig.subplots_adjust(left=.11,right=.963,bottom=.176,top=top)
    fig.text(.035,.95,title,fontsize=17,weight='bold',va='top')
    return fig,ax
def save(name):
    plt.savefig(OUT/(name+'.png'),dpi=220,facecolor='white')
    plt.close()
def legend(ax,n=2):
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.01),ncol=n,borderaxespad=0)
def timeaxis(ax):
    ax.set(xlim=(0,6.4),xticks=np.arange(0,6.5,.8),xlabel='Time from tray ready (s)')
    for z in [.4,3.6]:
        ax.axvline(z,color='#7e909d',lw=1.1,ls=':',zorder=1)
def steps(ax,ys,times=dt):
    for k in range(6):
        ax.plot(times,ys[:,k],color=colors[k],label=f'J{k+1}',ls='--' if k==3 or (k==5 and len(times)<len(dt)) else '-')
    timeaxis(ax)
    legend(ax,6)
fig,ax=frame('Joint angles during the first tray transfer',4.55)
steps(ax,q[a])
ax.set(ylim=(-185,94),ylabel='Joint angle (°)',yticks=[-150,-100,-50,0,50])
for x,s in [(.4,'Pickup'),(3.6,'Release')]:
    ax.text(x+.06,-176,s,color=muted,fontsize=11,va='bottom')
save('Joint-angles')
fig,ax=frame('Base and wrist rotation during the first transfer')
for j,name,c in [(0,'J1   Base',navy),(5,'J6   Wrist',green)]:
    ax.plot(dt,q[a,j],color=c,label=name)
    for x in [.4,3.6]:
        v=q[a,j][round(x*20)]
        ax.scatter(x,v,s=44,c=c,edgecolor='white',zorder=4)
        ax.annotate(f'{v:.2f}°',(x,v),xytext=(2,10 if x>1 else -20),textcoords='offset points',ha='center',color=c,weight='bold')
timeaxis(ax)
ax.set(ylabel='Joint angle (°)',ylim=(-160,62))
legend(ax)
save('Base-wrist')
fig,ax=frame('Gripper height at the same position on both layers')
for j,name,c,style in [(0,'Tray 1   Lower layer',navy,'-'),(9,'Tray 10   Upper layer',red,'--')]:
    z=xyz[window(j),2]
    ax.plot(dt,z,color=c,label=name,ls=style)
    ax.scatter(3.6,z[72],c=c,edgecolor='white',s=55,zorder=4)
    ax.annotate(f'{z[72]:.0f} mm',(3.6,z[72]),xytext=((4.26,260) if not j else (3.6,655)),
                arrowprops=dict(arrowstyle='-',color=c,lw=1.4),color=c,ha='left' if not j else 'center',weight='bold')
timeaxis(ax)
ax.set(ylabel='Tool height (mm)',ylim=(145,1190),yticks=[200,400,600,800,1000])
ax.text(.13,755,'Pickup at 960 mm',color=ink,fontsize=11)
legend(ax)
save('Gripper-height')
fig,ax=frame('Joint angular velocity during the first transfer')
dq=speed[np.flatnonzero(a)[:-1]]
steps(ax,dq,(dt[1:]+dt[:-1])/2)
ax.set(ylabel='Angular velocity (°/s)',ylim=(-116,116))
save('Velocity')
fig,ax=frame('Peak joint speed over all 18 transfers',4.8)
y=np.arange(6)
ax.barh(y,limits,height=.66,color='#DBE6F1',label='ABB axis maximum')
ax.barh(y,peak,height=.66,color=green,label='Peak over 50 ms intervals')
for i,(v,lim) in enumerate(zip(peak,limits)):
    ax.text(v+5,i,f'{v:.2f}',va='center',weight='bold',color=ink)
    ax.text(lim+5,i,str(lim),va='center',color=muted)
ax.set(yticks=y,yticklabels=['J'+str(i+1) for i in y],xlabel='Absolute angular speed (°/s)',xlim=(0,400))
ax.invert_yaxis()
ax.grid(axis='y',visible=False)
legend(ax)
save('Speed-limits')
fig,ax=frame('Cycle time by tray, including the initial feed')
for arr,name,c,mk in [(r,'Raised pallet (reconstructed)',red,'s'),(f,'Floor pallet',green,'o')]:
    ax.plot(arr[:,0],arr[:,10],marker=mk,ms=6,color=c,label=name)
    for j in [0,14]:
        ax.text(arr[j,0]+.22,arr[j,10]+.22,f'{arr[j,10]:.2f} s',color=c,weight='bold')
ax.axhspan(6,7,color='#DDF4ED',zorder=-2)
ax.axvline(9.5,color=muted,lw=1.2,ls='--')
ax.text(5,10.5,'Layer 1',color=muted,ha='center')
ax.text(14,10.5,'Layer 2',color=muted,ha='center')
ax.set(xlim=(.6,18.4),xticks=np.arange(1,19),ylim=(5.7,11.65),ylabel='Cycle time (s)',xlabel='Tray number')
legend(ax)
save('Cycle-time')
fig,ax=frame('Completed tray cycles over time')
for arr,name,c in [(f,'Floor pallet',green),(r,'Raised pallet (reconstructed)',red)]:
    ts=np.r_[0,arr[:,9]]
    ax.step(ts,np.arange(19),where='post',color=c,label=name,lw=2.6)
    ax.scatter(ts[-1],18,color=c,s=42,zorder=4)
    ax.text(ts[-1]-2.0,18.6,f'{ts[-1]:.2f} s',ha='right',weight='bold',color=c)
ax.set(xlim=(0,170),ylim=(0,20.4),yticks=np.arange(0,19,3),ylabel='Completed cycles',xlabel='Elapsed simulation time (s)')
legend(ax)
save('Completed-cycles')
fig,ax=frame('Throughput with an added wait after the last return')
for arr,delay,name,c,mk in [(f,fi,'Floor pallet',green,'o'),(r,ri,'Raised pallet (reconstructed)',red,'s')]:
    x=np.r_[0,delay[:,0]]
    rates=64800/np.r_[arr[-1,9],delay[:,1]]
    ax.plot(x,rates,marker=mk,color=c,label=name,ms=6)
    for i in [0,3,12]:
        ax.annotate(f'{rates[i]:.0f}',(x[i],rates[i]),xytext=(0,10),textcoords='offset points',ha='center',weight='bold',color=c)
ax.set(xlim=(-2,62),ylim=(255,610),xticks=np.arange(0,61,5),ylabel='Equivalent trays per hour',xlabel='Simulated idle time per pallet (s)')
legend(ax)
save('Exchange-delay')

# Separate the two identical plan locations by layer in the 3D view and maps.
fig,axes=plt.subplots(1,2,figsize=(10,5.4))
fig.subplots_adjust(left=.09,right=.965,top=.79,bottom=.16,wspace=.22)
fig.text(.035,.955,'Tray centre error at release (µm)',weight='bold',fontsize=17,va='top')
cmap=LinearSegmentedColormap.from_list('residual',['#EFF6FA','#9BD7D1','#267E84','#103764'])
for layer,ax in enumerate(axes):
    vals=f[9*layer:9*layer+9,11].reshape(3,3)*1000
    ax.grid(False)
    ax.imshow(vals,cmap=cmap,vmin=.1,vmax=.4,aspect='auto')
    ax.set(xticks=range(3),xticklabels=['−1420','−1120','−820'],yticks=range(3),
           yticklabels=['−1120','−1350','−1580'],xlabel='x (mm)')
    ax.set_title(['Lower layer','Upper layer'][layer],weight='bold',fontsize=14,pad=10)
    for (j,k),v in np.ndenumerate(vals):
        c='white' if v>=.265 else ink
        ax.text(k,j-.09,f'{v:.2f}',ha='center',va='center',color=c,weight='bold',fontsize=16)
        ax.text(k,j+.21,f'Tray {layer*9+j*3+k+1}',ha='center',va='center',color=c,fontsize=10)
    for spine in ax.spines.values(): spine.set_visible(False)
fig.text(.092,.848,'y (mm)',color=muted,fontsize=11)
fig.text(.50,.033,'Darker cells indicate larger numerical errors. Both layers use the same scale.',ha='center',fontsize=11,color=muted)
save('Placement-map')
def outbound(row):
    return xyz[(t>=row[7]+.4-1e-8)&(t<=row[8])]
fig,ax=frame('Recorded tool paths and horizontal reach',6.1,top=.805)
ax.set_aspect('equal')
ax.add_patch(Arc((0,0),5100,5100,theta1=180,theta2=360,ls='--',color=muted,lw=1.7))
ax.add_patch(Rectangle((-1595,-1740),950,780,facecolor='#DAEEE8',edgecolor=green,lw=1.4))
for row in f[:9]:
    pts=outbound(row)
    ax.plot(*pts[:,:2].T,color=navy,lw=1.5,alpha=.7)
    ax.scatter(*pts[-1,:2],s=68,color=green,edgecolor='white',zorder=4)
ax.plot([0,-1420],[0,-1580],ls=':',lw=1.3,color=red)
ax.text(-1170,-510,'2.124 m',color=red,weight='bold')
ax.scatter(0,0,c=ink,marker='^',s=100)
ax.text(120,-20,'Base',va='center',weight='bold')
ax.scatter(*outbound(f[0])[0,:2],s=100,color=red,marker='s',zorder=5)
ax.text(1250,-1380,'Pickup',ha='left',va='center',color=red,weight='bold')
ax.text(-1360,-856,'9 shared targets',ha='center',color=green,weight='bold')
ax.text(0,-2280,'2.55 m nominal reach',ha='center',color=muted)
ax.set(xlim=(-2700,2700),ylim=(-2700,200),xlabel='World x (mm)',ylabel='World y (mm)')
fig.text(.035,.853,'Top view of both layers. The dashed arc is a distance reference only.',color=muted)
save('Reach')
fig=plt.figure(figsize=(11,6.9))
fig.text(.035,.954,'Recorded 3D paths from pickup to release',weight='bold',fontsize=18,va='top')
fig.text(.035,.881,'18 transfers from one conveyor position to nine positions on each layer',fontsize=13,color=muted)
ax=fig.add_axes([.05,.045,.87,.745],projection='3d',computed_zorder=False)
ax.set_proj_type('ortho')
ax.set_box_aspect([2.8,1.25,1.35],zoom=1.27)
ax.view_init(elev=24,azim=-63)
for panel in [ax.xaxis,ax.yaxis,ax.zaxis]:
    panel.pane.set_facecolor('#F3F7F9')
    panel.pane.set_edgecolor('#E3EAF0')
    panel.set_tick_params(labelsize=10)
for row in f:
    pts=outbound(row)
    c=navy if row[1]==1 else red
    ax.plot(*pts.T,color=c,alpha=.76,lw=1.75,ls='-' if row[1]==1 else '--',zorder=3)
    ax.scatter(*pts[-1],s=39,color=c,edgecolor='white',lw=.6,zorder=5)
ax.scatter(*outbound(f[0])[0],marker='s',s=75,color=green,zorder=6)
ax.set(xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)',xticks=[-1400,-800,-200,400,1000],
       yticks=[-1580,-1350,-1120],zticks=[275,415,650,850,1080],zlim=(200,1120))
fig.legend(handles=[Line2D([],[],color=green,marker='s',ls='None',label='Pickup'),
    Line2D([],[],color=navy,label='Lower layer'),Line2D([],[],color=red,ls='--',label='Upper layer')],
    loc='upper center',bbox_to_anchor=(.5,.852),ncol=3)
save('Tool-path')

