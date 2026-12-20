"""LunaPath interactive route planner."""
import numpy as np
import streamlit as st

# start streamlit when vs code runs this file directly
if __name__=="__main__" and not st.runtime.exists():
    import subprocess
    import sys

    raise SystemExit(subprocess.call([sys.executable,"-m","streamlit","run",__file__]))

from streamlit_image_coordinates import streamlit_image_coordinates
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

from lunapath import (
    ALGORITHMS,check_results,compare,load_terrain,prepare,run_search,table,valid
)

st.set_page_config(page_title="LunaPath",layout="wide")

# share the read-only rasters across reruns
terrain=st.cache_resource(show_spinner="Loading lunar terrain…")(load_terrain)
try:
    elevation,slope=terrain()
except (OSError,ValueError) as error:
    st.error(str(error))
    st.stop()

state=st.session_state
first_load="settings" not in state
if first_load:
    state.settings=(1500,1500,100,20.0,2.0)
    state.points=[(80,15),(15,85)]
    state.results=[]

with st.sidebar:
    st.header("Terrain settings")
    st.caption(f"Site 01  ·  {slope.shape[0]} × {slope.shape[1]} cells")
    with st.form("terrain"):
        row,col,size,limit,weight=state.settings
        left,right=st.columns(2)
        row=left.number_input("Crop row",0,value=row)
        col=right.number_input("Crop column",0,value=col)
        size=st.number_input("Grid size",5,200,size)
        limit=st.slider("Slope limit (°)",0.5,90.0,limit,0.5)
        weight=st.number_input("Slope penalty",0.0,value=weight,step=0.5,
            help="Higher values make steep cells more expensive to cross.")
        if st.form_submit_button("Load terrain",type="primary",width="stretch"):
            try:
                prepare(elevation,slope,row,col,size,limit,weight)
            except ValueError as error:
                st.error(f"{error}. The previous map is still active.")
            else:
                state.settings=(row,col,size,limit,weight)
                state.points=[]
                state.results=[]
    st.caption("Cells above the slope limit or missing terrain data are blocked.")

row,col,size,limit,weight=state.settings
elev,slp,grid,cost=prepare(elevation,slope,*state.settings)
if first_load:
    if all(valid(grid,p) for p in state.points):
        state.results=[run_search("A*",grid,cost,*state.points)]
    else:
        state.points=[]

def clear_points():
    state.points=[]
    state.results=[]

def click():
    image=state.terrain_map
    # convert screen pixels to a grid row and column
    r=image["y"]*size//image["height"]
    c=image["x"]*size//image["width"]
    point=(r,c)
    if not valid(grid,point):
        st.toast("Blocked cell. Choose a coloured cell.")
    elif len(state.points)==1 and point==state.points[0]:
        st.toast("Choose a different goal.")
    else:
        if len(state.points)==2:
            state.points=[]
        state.points.append(point)
        state.results=[]
