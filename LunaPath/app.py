"""LunaPath interactive route planner."""
import numpy as np
import streamlit as st

from streamlit_image_coordinates import streamlit_image_coordinates
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

from lunapath import load_terrain,prepare,valid
from lunapath import ALGORITHMS,run_search,compare,check_results,table

st.set_page_config(page_title="LunaPath",layout="wide")

#reuses terrain data across reruns
@st.cache_resource(show_spinner="Loading lunar terrain…")
def terrain():
    return load_terrain()

try:
    elevation,slope=terrain()
except (OSError,ValueError) as error:
    st.error(str(error))
    st.stop()

state=st.session_state

def clear_points():
    state.points=[]
    state.results=[]

#prepares the initial map once per session
first_load="terrain_data" not in state
if first_load:
    state.settings=(1500,1500,100,20.0,2.0)
    state.terrain_data=prepare(elevation,slope,*state.settings)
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
        load=st.form_submit_button("Load terrain",type="primary",width="stretch")

    if load:
        #keeps the previous map if validation fails
        try:
            terrain_data=prepare(elevation,slope,row,col,size,limit,weight)
        except ValueError as error:
            st.error(f"{error}. The previous map is still active.")
        else:
            state.settings=(row,col,size,limit,weight)
            state.terrain_data=terrain_data
            #clears the old route when terrain changes
            clear_points()

    st.caption("Cells above the slope limit or missing terrain data are blocked.")

row,col,size,limit,weight=state.settings
elev,slp,grid,cost=state.terrain_data

if first_load:
    start,goal=state.points
    if valid(grid,start) and valid(grid,goal):
        result=run_search("A*",grid,cost,start,goal)
        state.results=[result]
    else:
        clear_points()

def click():
    image=state.terrain_map
    #converts click pixels to grid coordinates
    r=image["y"]*size//image["height"]
    c=image["x"]*size//image["width"]
    point=(r,c)

    if not valid(grid,point):
        st.toast("Choose a traversable cell.")
        return

    #rejects a goal that matches the start
    if len(state.points)==1 and point==state.points[0]:
        st.toast("Choose a different goal.")
        return

    #starts a new route on the third valid click
    if len(state.points)==2:
        clear_points()

    state.points.append(point)
    state.results=[]
