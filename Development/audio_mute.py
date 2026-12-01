"""Playlist-only mute intervals; independent of whether a clip has its own audio."""
def playlist_mute_filter(items,cfg,fps):
    selected=set(cfg.get('music_muted_videos',[]))
    intervals=[]
    for item in items:
        if item['video'] and item['frames']>0 and (cfg.get('mute_music_all',False) or item['path'] in selected):
            start=item['start']/fps;end=(item['start']+item['frames'])/fps
            if intervals and start<=intervals[-1][1]:intervals[-1]=(intervals[-1][0],max(end,intervals[-1][1]))
            else:intervals.append((start,end))
    if not intervals:return ''
    mask='1'
    for start,end in intervals:mask=f'if(gte(t,{start:.12g})*lt(t,{end:.12g}),0,{mask})'
    # aeval evaluates the gate for each sample, unlike volume:eval=frame.
    return ",aformat=channel_layouts=stereo,aeval=exprs='val(0)*("+mask+")|val(1)*("+mask+")'"
