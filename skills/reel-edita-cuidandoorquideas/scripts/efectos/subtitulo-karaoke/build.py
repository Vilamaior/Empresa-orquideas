#!/usr/bin/env python3
"""subtitulo-karaoke / build.py: escribe index.html con la pildora karaoke sobre las palabras REALES de
work/words-ajustadas.json (measure.py). El reparto en lineas y el tamano de letra se calculan en el propio
navegador con un canvas real (medicion exacta), no en Python.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

# =====================================================================================  BLOQUE CLIP
KEYWORD_COLOR = '#A8C69F'   # verde salvia: palabra que suena y ya dichas
BASE_COLOR = '#6E8C68'      # verde apagado: palabras aun no dichas (Zalo quiere subtitulos en verde)
PILL_BG = 'rgba(11,13,11,.88)'  # negro carbon
FONT = 'Inter'
MAX_WORDS_PER_GROUP = 4
BOTTOM = 820        # px desde abajo: por encima de la zona de la interfaz de las apps (sin cara en plano)
# =====================================================================================

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    words = fxlib.read(os.path.join(HERE, 'work', 'words-ajustadas.json'))
    if not words:
        sys.exit('falta work/words-ajustadas.json: corre measure.py primero')
    words_js = json.dumps([{'text': w['text'], 'start': w.get('onset', w['start']), 'end': w.get('end', w.get('onset', w['start']) + 0.3)}
                          for w in words], ensure_ascii=False)

    style = f"""
#pill-karaoke{{pointer-events:none;position:absolute;inset:0;overflow:hidden;background:transparent;font-family:'{FONT}',Arial,sans-serif}}
.safe-zone{{position:absolute;bottom:{BOTTOM}px;left:50%;transform:translateX(-50%);width:940px;height:300px;
  display:flex;align-items:center;justify-content:center}}
.caption-group{{position:absolute;left:0;top:0;width:940px;height:300px;display:flex;align-items:center;
  justify-content:center;opacity:0}}
.caption-pill{{width:auto;max-width:940px;padding:22px 44px 26px;border-radius:26px;background:{PILL_BG};
  box-shadow:0 4px 18px rgba(0,0,0,.22);text-align:center}}
.caption-copy{{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;
  color:{BASE_COLOR};font-family:'{FONT}',Arial,sans-serif;font-weight:700;line-height:1.18}}
.caption-line{{display:flex;justify-content:center;gap:14px;width:100%;max-width:900px;line-height:1.18;
  white-space:nowrap;overflow:visible}}
.caption-word{{display:inline-block;color:{BASE_COLOR}}}
"""
    body = f"""
<video id="a-roll" class="clip" src="assets/aroll.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}"
       data-track-index="0" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>
<audio id="a-roll-audio" src="assets/aroll.mp4" data-start="0" data-duration="{dur:.3f}" data-track-index="2" data-volume="1"></audio>
<div id="pill-karaoke" class="clip" data-start="0" data-duration="{dur:.3f}" data-track-index="1">
  <div class="caption-layer" style="position:absolute;inset:0;z-index:20">
    <div id="caption-stage" class="safe-zone"></div>
  </div>
</div>
"""
    # Logica de agrupado/reparto en lineas: ver piloto-efectos/subtitulo-karaoke (generalizada: WORDS viene de
    # words-ajustadas.json real, no de un transcript fijo; colores y fuente vienen del bloque CLIP).
    script = f"""
(function(){{
  var DURATION = {dur:.4f};
  var PILL_MAX_WIDTH = 940, PILL_MIN_PADDING_X = 26, PILL_MAX_PADDING_X = 44, FONT_WIDTH_SAFETY = 1.18;
  var FONT_FAMILY = "{FONT}", FONT_WEIGHT = "700", BASE_FONT_SIZE = 58, MIN_FONT_SIZE = 40;
  var MAX_WORDS_PER_GROUP = {MAX_WORDS_PER_GROUP}, WORD_SPACING = 14, PAUSE_THRESHOLD = 0.1, GROUP_END_BUFFER = 0.3;
  var COLOR_INACTIVE = "{BASE_COLOR}", COLOR_ACTIVE = "{KEYWORD_COLOR}", COLOR_FADE_DURATION = 0.1, WORD_FADE_LEAD = 0.05;
  var WORDS_RAW = {words_js};

  function normalizeWords(raw){{
    return raw.map(function(w){{ return {{text:String(w.text||"").trim(),
      start:Math.max(0,Number(w.start)||0), end:Math.min(DURATION,Math.max(Number(w.start)||0,Number(w.end)||0))}}; }})
      .filter(function(w){{ return w.text.length>0; }});
  }}
  var mc=document.createElement("canvas"), ctx=mc.getContext("2d");
  function measureWordWidth(t,fs){{ ctx.font=FONT_WEIGHT+" "+fs+"px "+FONT_FAMILY; return ctx.measureText(t).width*FONT_WIDTH_SAFETY; }}
  function measureLineWidth(ws,fs){{ return ws.reduce(function(t,w,i){{return t+measureWordWidth(w.text,fs)+(i?WORD_SPACING:0);}},0); }}
  function splitLinesForGroup(ws,fs){{
    var maxW=PILL_MAX_WIDTH-PILL_MIN_PADDING_X*2;
    if(ws.some(function(w){{return measureWordWidth(w.text,fs)>maxW;}})) return null;
    if(measureLineWidth(ws,fs)<=maxW) return [ws];
    var best=null,bestImb=Infinity;
    for(var s=1;s<ws.length;s++){{
      var a=ws.slice(0,s),b=ws.slice(s),aw=measureLineWidth(a,fs),bw=measureLineWidth(b,fs);
      if(aw<=maxW&&bw<=maxW){{ var imb=Math.abs(aw-bw); if(imb<bestImb){{best=[a,b];bestImb=imb;}} }}
    }}
    return best;
  }}
  function fitsInTwoLinesAtSize(ws,fs){{ return splitLinesForGroup(ws,fs)!==null; }}
  function planPillLayout(ws,fs){{
    var lines=splitLinesForGroup(ws,fs)||[ws];
    var widest=lines.reduce(function(m,l){{return Math.max(m,measureLineWidth(l,fs));}},0);
    var pad=Math.max(PILL_MIN_PADDING_X,Math.min(PILL_MAX_PADDING_X,Math.floor((PILL_MAX_WIDTH-widest)/2)));
    return {{lines:lines,padX:pad,pillWidth:Math.min(PILL_MAX_WIDTH,Math.ceil(widest+pad*2))}};
  }}
  function makeGroups(ws){{
    var groups=[],cur=[];
    ws.forEach(function(w,i){{
      var test=cur.concat([w]), next=ws[i+1];
      if(test.length>MAX_WORDS_PER_GROUP || !fitsInTwoLinesAtSize(test,BASE_FONT_SIZE)){{
        if(cur.length) groups.push({{words:cur.slice(),start:cur[0].start,end:cur[cur.length-1].end}});
        cur=[w]; return;
      }}
      cur.push(w);
      var hasPunct=/[,.:!?]$/.test(w.text), pause=next?next.start-w.end:0, naturalPause=pause>=PAUSE_THRESHOLD;
      if(cur.length>=MAX_WORDS_PER_GROUP||!next||hasPunct||naturalPause){{
        groups.push({{words:cur.slice(),start:cur[0].start,end:cur[cur.length-1].end}}); cur=[];
      }}
    }});
    if(cur.length) groups.push({{words:cur.slice(),start:cur[0].start,end:cur[cur.length-1].end}});
    return groups;
  }}
  function fontSizeForGroup(ws){{ var s=BASE_FONT_SIZE; while(s>MIN_FONT_SIZE&&!fitsInTwoLinesAtSize(ws,s)) s-=2; return s; }}
  function buildCaptions(groups){{
    var stage=document.getElementById("caption-stage");
    groups.forEach(function(g,gi){{
      var ge=document.createElement("div"),pe=document.createElement("div"),ce=document.createElement("div");
      var fs=fontSizeForGroup(g.words);
      ge.id="caption-group-"+gi; ge.className="caption-group";
      pe.className="caption-pill"; ce.className="caption-copy"; ce.style.fontSize=fs+"px";
      var idx=g.words.map(function(w,wi){{return {{text:w.text,start:w.start,end:w.end,wordIndex:wi}};}});
      var layout=planPillLayout(idx,fs);
      pe.style.width=layout.pillWidth+"px"; pe.style.paddingLeft=layout.padX+"px"; pe.style.paddingRight=layout.padX+"px";
      layout.lines.slice(0,2).forEach(function(lw){{
        var le=document.createElement("div"); le.className="caption-line";
        lw.forEach(function(w){{ var we=document.createElement("span"); we.id="caption-word-"+gi+"-"+w.wordIndex;
          we.className="caption-word"; we.textContent=w.text; le.appendChild(we); }});
        ce.appendChild(le);
      }});
      pe.appendChild(ce); ge.appendChild(pe); stage.appendChild(ge);
    }});
  }}
  var WORDS=normalizeWords(WORDS_RAW), GROUPS=makeGroups(WORDS);
  buildCaptions(GROUPS);
  GROUPS.forEach(function(g,gi){{
    var ge=document.getElementById("caption-group-"+gi), nx=GROUPS[gi+1], last=gi===GROUPS.length-1;
    var vEnd=last?DURATION:Math.min(nx.start,g.end+GROUP_END_BUFFER), vStart=Math.max(0,g.start);
    vEnd=Math.max(vStart+0.01,vEnd);
    tl.set(ge,{{opacity:1}},vStart); tl.set(ge,{{opacity:0}},vEnd);
    g.words.forEach(function(w,wi){{
      var we=document.getElementById("caption-word-"+gi+"-"+wi), first=wi===0;
      var ws2=Math.max(vStart,w.start-WORD_FADE_LEAD);
      tl.set(we,{{color:first?COLOR_ACTIVE:COLOR_INACTIVE}},vStart);
      if(!first) tl.to(we,{{color:COLOR_ACTIVE,duration:COLOR_FADE_DURATION,ease:"none"}},ws2);
    }});
  }});
}})();
"""
    fxlib.write_index(HERE, 'subtitulo-karaoke', dur, body, style, script, bg='#000')
    fxlib.write(os.path.join(HERE, 'work', 'build.json'), {'frames': n, 'duration': dur, 'words': len(words)})
    print(f'{len(words)} palabras reales, pildora a {BOTTOM}px del fondo')
    print('clean')


if __name__ == '__main__':
    main()
