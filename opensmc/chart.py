from .structure import Candle
from .fvg import gap_updates

"""Plotly chart; annotations begin at event confirmation, not pivot origin."""
def market_chart(df,result,plans,visible=150, overlays=None):
    import plotly.graph_objects as go
    overlays=set(['Structure','Liquidity','FVG','OB','Plans'] if overlays is None else overlays)
    view=df.tail(visible)
    start=len(df)-len(view)
    times=df["timestamp"].tolist()
    fig=go.Figure(go.Candlestick(x=view.timestamp,open=view.open,high=view.high,low=view.low,close=view.close,
        increasing_line_color="#26a69a",decreasing_line_color="#ef5350",name="OHLC"))
    for b in result["breaks"] if "Structure" in overlays else []:
        if b.index>=start:
            fig.add_annotation(x=times[b.index],y=b.level,text=b.kind,showarrow=True,
                arrowhead=2,font=dict(color="#26a69a" if b.direction=="bullish" else "#ef5350"))
    for e in result["liquidity"] if "Liquidity" in overlays else []:
        if e.kind=="SWEEP" and e.index>=start:
            fig.add_trace(go.Scatter(x=[times[e.index]],y=[e.price],mode="markers",marker=dict(color="#fbbf24",size=9,symbol="diamond"),name=e.side+" sweep",showlegend=False))
    ends={(e.side,e.pivot_index):e.index for e in result["liquidity"] if e.kind in ("SWEEP","CONSUMED")}
    if "Liquidity" in overlays:
        for e in [e for e in result["liquidity"] if e.kind=="LEVEL"][-60:]:
            end=ends.get((e.side,e.pivot_index),len(df)-1)
            if end>=start:
                fig.add_shape(type="line",x0=times[max(start,e.index)],x1=times[end],y0=e.price,y1=e.price,line=dict(color="#fbbf24",dash="dot"))
                fig.add_annotation(x=times[end],y=e.price,text=e.side,showarrow=False,font=dict(size=9,color="#fbbf24"))
    filled={g.index:i for i,k,g in gap_updates([Candle(h,l) for h,l in zip(df.high,df.low)]) if k=="FILLED"} if "FVG" in overlays else {}
    def zone(i,end,low,high,label,color):
        if end>=start:
            fig.add_shape(type="rect",x0=times[max(start,i)],x1=times[end],y0=low,y1=high,fillcolor=color,opacity=.18,line=dict(color=color),layer="below")
            fig.add_annotation(x=times[max(start,i)],y=(low+high)/2,text=label,showarrow=False,font=dict(size=10,color=color))
    if "FVG" in overlays:
        for g in result["gaps"][-30:]:
            zone(g.index,filled.get(g.index,len(df)-1),g.low,g.high,"FVG","#26a69a" if g.direction=="bullish" else "#ef5350")
    invalid={(e.direction,e.origin):e.index for e in result["blocks"] if e.kind=="INVALIDATED"}
    if "OB" in overlays:
        for e in [e for e in result["blocks"] if e.kind=="CREATED"][-30:]:
            zone(e.index,invalid.get((e.direction,e.origin),len(df)-1),e.low,e.high,"OB","#a78bfa")
    if "Plans" in overlays and plans and plans[-1]["index"]>=start:
        p=plans[-1]
        levels=[("Entry",p["entry"],"#94a3b8"),("SL",p["stop"],"#ef5350")]+[(f"TP{i+1}",t,"#26a69a") for i,t in enumerate(p["targets"])]
        for label,y,color in levels:
            fig.add_shape(type="line",x0=times[p["index"]],x1=times[-1],y0=y,y1=y,line=dict(color=color,dash="dot"))
            fig.add_annotation(x=times[-1],y=y,text=label,showarrow=False,xanchor="left",font=dict(color=color))
    fig.update_layout(template="plotly_dark",height=650,xaxis_rangeslider_visible=False,margin=dict(l=15,r=65,t=20,b=20),yaxis_side="right",showlegend=False)
    return fig
