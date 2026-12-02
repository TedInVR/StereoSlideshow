"""Pad each full-SBS eye separately, without stretching the source."""
def export_filter(eye_width,height,cfg):
    if not cfg.get('pad_xbp',False) or cfg.get('eye_aspect')!='4:3':return ''
    target=2*round(height*16/9/2)
    # Align padding to the chroma grid used by yuv420p.
    offset=2*round((target-eye_width)/4)
    return (f'[0:v]split=2[l][r];'
            f'[l]crop={eye_width}:{height}:0:0,pad={target}:{height}:{offset}:0:black[lp];'
            f'[r]crop={eye_width}:{height}:{eye_width}:0,pad={target}:{height}:{offset}:0:black[rp];'
            '[lp][rp]hstack=inputs=2,setsar=1[xbp]')
