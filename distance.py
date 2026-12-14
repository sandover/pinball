"""Show how weakly the nine-day record constrains the distance."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
samples = np.genfromtxt(root/"orbit/profile.csv", names=True, delimiter=",", dtype=None, encoding="utf8")
ok = (samples["optimizer_converged"] == True) & (samples["rms_arcsec"] <= .3)
x, y = samples["radius_au"][ok], samples["rms_arcsec"][ok]
navy = "#10243d"
fig, ax = plt.subplots(figsize=(10,3.8), facecolor=navy)
fig.subplots_adjust(left=.09,right=.965,top=.73,bottom=.24)
ax.set_facecolor(navy)
for value,name in [(9.6,"Saturn"),(19.2,"Uranus"),(30.1,"Neptune")]:
    ax.axvline(value,color="#7193ae",ls=":",lw=1.2)
    ax.text(value,.305,name,ha="center",color="#b8d9ec")
ax.axhline(.25,color="#ffa74c",ls="--",lw=1)
ax.text(29.7,.257,'0.25″ cutoff',ha='right',color='#ffa74c')
ax.plot(x,y,"o-",color="#69e4db",markersize=3.2,lw=1)
ax.set(xlim=(8.5,31.5),ylim=(.10,.33),yticks=[.10,.15,.20,.25,.30],xticks=[10,12,14,16,18,20,22,24,26,28,30])
ax.tick_params(colors="white",length=0,pad=6)
ax.spines[:].set_visible(False)
ax.set_ylabel('Fit error (arcseconds)',color='white')
ax.set_xlabel('Trial distance from the Sun in March 2015  •  Earth = 1',color='white',labelpad=7)
fig.text(.05,.875,'How far away was Pinball?',color='white',weight='bold',fontsize=18)
fig.text(.05,.79,'Each dot represents one trial orbit. Lower means a closer fit to the 15 positions.',color='#b8d9ec',fontsize=11)
fig.savefig(root/"distance.png",dpi=165)
