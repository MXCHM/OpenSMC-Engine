"""Plotly chart; annotations begin at event confirmation, not pivot origin."""
def market_chart(df,result,plans,visible=150):
    import plotly.graph_objects as go
    view=df.tail(visible)
    start=len(df)-len(view)
    times=df["timestamp"].tolist()
    fig=go.Figure(go.Candlestick(x=view.timestamp,open=view.open,high=view.high,low=view.low,close=view.close,
        increasing_line_color="#26a69a",decreasing_line_color="#ef5350",name="OHLC"))
    for b in result["breaks"]:
        if b.index>=start:
            fig.add_annotation(x=times[b.index],y=b.level,text=b.kind,showarrow=True,
                arrowhead=2,font=dict(color="#26a69a" if b.direction=="bullish" else "#ef5350"))
    for e in result["liquidity"]:
        if e.kind=="SWEEP" and e.index>=start:
            fig.add_trace(go.Scatter(x=[times[e.index]],y=[e.price],mode="markers",marker=dict(color="#fbbf24",size=9,symbol="diamond"),name=e.side+" sweep",showlegend=False))
    for g in result["gaps"][-30:]:
        if g.index>=start:
            fig.add_shape(type="rect",x0=times[g.index],x1=times[g.index],y0=g.low,y1=g.high,line=dict(color="#64748b",width=3))
            fig.add_annotation(x=times[g.index],y=(g.low+g.high)/2,text="FVG",showarrow=False,font=dict(size=10))
    for e in result["blocks"]:
        if e.kind=="CREATED" and e.index>=start:
            fig.add_shape(type="rect",x0=times[e.index],x1=times[e.index],y0=e.low,y1=e.high,line=dict(color="#a78bfa",width=4))
            fig.add_annotation(x=times[e.index],y=(e.low+e.high)/2,text="OB",showarrow=False,font=dict(size=10))
    if plans and plans[-1]["index"]>=start:
        p=plans[-1]
        levels=[("Entry",p["entry"],"#94a3b8"),("SL",p["stop"],"#ef5350")]+[(f"TP{i+1}",t,"#26a69a") for i,t in enumerate(p["targets"])]
        for label,y,color in levels:
            fig.add_shape(type="line",x0=times[p["index"]],x1=times[-1],y0=y,y1=y,line=dict(color=color,dash="dot"))
            fig.add_annotation(x=times[-1],y=y,text=label,showarrow=False,xanchor="left",font=dict(color=color))
    fig.update_layout(template="plotly_dark",height=650,xaxis_rangeslider_visible=False,margin=dict(l=15,r=65,t=20,b=20),yaxis_side="right",showlegend=False)
    return fig
