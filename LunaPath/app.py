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

def draw(result,layer,show_explored):
    fig=Figure(figsize=(7,7),dpi=120)
    ax=fig.add_axes([0,0,1,1])
    colors=LinearSegmentedColormap.from_list("ridge",["#24455f","#468b99","#abd6c7","#f6d59d","#d67b57"])
    #shows masked cells in dark blue
    colors.set_bad("#080e1c")
    if layer=="Slope":
        values=slp
    else:
        values=elev
    ax.imshow(np.ma.masked_where(grid==1,values),cmap=colors,interpolation="nearest")
    if result:
        if show_explored:
            #splits grid coordinates into rows and columns for plotting
            rows,cols=zip(*result["explored"])
            ax.scatter(cols,rows,s=min(30,(300/size)**2),color="#c6e4ff",alpha=.4)
        if result["path"]:
            rows,cols=zip(*result["path"])
            #draws a dark outline under the yellow route
            ax.plot(cols,rows,color="#10233f",lw=6)
            ax.plot(cols,rows,color="#fff49b",lw=3)
    for (r,c),color in zip(state.points,["#34edbb","#ff846a"]):
        ax.scatter(c,r,s=190,color=color,edgecolors="#09162e",linewidths=2,zorder=4)
    ax.set_axis_off()
    #converts the figure to pixels for the clickable map
    canvas=FigureCanvasAgg(fig)
    canvas.draw()
    return np.asarray(canvas.buffer_rgba())

map_panel,controls=st.columns([1.45,1],gap="large")
with controls:
    with st.container(border=True):
        algorithm=st.selectbox("Algorithm",ALGORITHMS,index=3)
        for i,label in enumerate(["Start","Goal"]):
            point=state.points[i] if i<len(state.points) else "Select on map"
            st.write(f"**{label}**  {point}")
        st.caption("Click the map to set a start and goal (row, column). A third click starts over.")
        #enables searches once both points are selected
        if len(state.points)==2:
            ready=True
        else:
            ready=False
        if st.button("Find route",type="primary",disabled=not ready,width="stretch"):
            state.results=[run_search(algorithm,grid,cost,*state.points)]
        left,right=st.columns(2)
        if left.button("Compare all",disabled=not ready,width="stretch"):
            state.results=compare(grid,cost,*state.points)
            check_results(grid,cost,*state.points,state.results)
        right.button("Clear points",on_click=clear_points,width="stretch")

    #finds the selected algorithm's result without rerunning the search
    result=None
    if state.results:
        for r in state.results:
            if r["algorithm"]==algorithm:
                result=r
                break
        if result:
            st.subheader(f"{algorithm} results")
            if not result["found"]:
                st.warning("No connected route. Try another goal or slope limit.")
            left,right=st.columns(2)
            if result["found"]:
                left.metric("Distance",f'{result["distance_m"]} m')
                right.metric("Travel cost",f'{result["path_cost"]:,.1f}')
            else:
                left.metric("Distance","—")
                right.metric("Travel cost","—")
            left.metric("Cells expanded",f'{result["expanded"]:,}')
            right.metric("Search time",f'{result["runtime_ms"]:.2f} ms')
        else:
            st.info("Choose Find route to run this algorithm.")

with map_panel:
    left,right=st.columns(2)
    layer=left.radio("Map layer",["Slope","Elevation"],horizontal=True,label_visibility="collapsed")
    show_explored=right.toggle("Show explored cells")
    st.caption(f"Origin ({row}, {col}) · {size*5} × {size*5} m · {grid.mean():.1%} blocked")
    #passes each map click to the point selection function
    streamlit_image_coordinates(draw(result,layer,show_explored),key="terrain_map",
        width="stretch",cursor="crosshair",on_click=click,png_compression_level=3)
    st.caption("Blue → amber · low to high   |   Black · blocked   |   Yellow · route")


#shows the comparison table after a multi-algorithm search
if len(state.results)>1:
    st.subheader("Algorithm comparison")
    st.caption("Change the algorithm above to view each route on the map.")
    df=table(state.results).rename(columns={"algorithm":"Algorithm","found":"Found",
        "distance_m":"Distance (m)","path_cost":"Travel cost","expanded":"Expanded","runtime_ms":"Time (ms)"})
    st.dataframe(df.round(2),hide_index=True,width="stretch")
