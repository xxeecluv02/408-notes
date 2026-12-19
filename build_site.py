#!/usr/bin/env python3
"""把本地 408 笔记 index.html 拷贝一份并注入「手机竖屏适配」CSS/JS，写成本站点的 index.html。
本地 ~/Documents/408笔记/index.html 从不被修改。"""
import pathlib

SRC = pathlib.Path("/Users/susu/Documents/408笔记/index.html")
OUT = pathlib.Path(__file__).resolve().parent

CSS = r"""
<style id="mobile-fit">
/* ---------- 手机竖屏适配（只注入网站版，本地文件不动） ---------- */
@media (max-width: 760px){
  .m-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;max-width:100%}
  .toc-item{white-space:normal;text-align:left}
  .subh{flex-wrap:wrap}
  .subh i{white-space:normal;margin-left:0}
}
</style>
"""

JS = r"""
<script id="mobile-fit-js">
(function(){
  var W = 760;
  /* 这些块被挤窄后会很难看：横向滑动时给它们留一个舒服的最小宽度 */
  var MIN = {
    rs3: 560, carry: 540, kfig: 520, kstruct: 520, es1: 420, cmptbl: 520,
    fieldtbl: 720, figbox: 600, mailflow: 760, ttlflow: 520, tcpgrp: 520,
    xgmat: 940, xgm2: 940, addr3: 360, fieldmap: 420, opmap: 420, 'sv-auxrow': 420
  };
  function isFlexOrGrid(el){
    var d = getComputedStyle(el).display;
    return d.indexOf('flex') >= 0 || d.indexOf('grid') >= 0;
  }
  function insideScroller(el){
    var p = el.parentElement;
    while (p && p !== document.body){
      if (p.classList && p.classList.contains('m-scroll')) return true;
      var cs = getComputedStyle(p);
      if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') return true;
      p = p.parentElement;
    }
    return false;
  }
  function apply(){
    if (!window.matchMedia('(max-width:' + W + 'px)').matches) return 0;
    var root = document.querySelector('.wrap') || document.body;
    var els = root.querySelectorAll('*');
    var offenders = [];
    for (var i = 0; i < els.length; i++){
      var el = els[i];
      if (el.namespaceURI !== 'http://www.w3.org/1999/xhtml') continue;
      if (el.closest('.toc') || insideScroller(el)) continue;
      if (el.clientWidth === 0) continue;
      var cs = getComputedStyle(el);
      if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') continue;
      var d = cs.display;
      if (d === 'inline' || d === 'inline-block' || d === 'inline-flex' || d === 'inline-grid' || d === 'contents' || d === 'table-cell' || d === 'table-row') continue;
      if (el.tagName !== 'TABLE' && el.closest('table')) continue;
      if (el.parentElement && isFlexOrGrid(el.parentElement)) continue;
      var bad = el.scrollWidth > el.clientWidth + 4;
      if (!bad && el.parentElement) bad = el.getBoundingClientRect().width > el.parentElement.clientWidth + 4;
      if (bad) offenders.push(el);
    }
    var set = new Set(offenders);
    var leaves = offenders.filter(function(el){
      for (var c = el.firstElementChild; c; c = c.nextElementSibling) if (set.has(c)) return false;
      return true;
    });
    var n = 0;
    leaves.forEach(function(el){
      if (el.closest('.m-scroll')) return;
      var need = el.scrollWidth;
      for (var k in MIN) if (el.classList.contains(k)) need = Math.max(need, MIN[k]);
      var w = document.createElement('div');
      w.className = 'm-scroll';
      el.parentNode.insertBefore(w, el);
      w.appendChild(el);
      if (!el.style.minWidth) el.style.minWidth = need + 'px';
      n++;
    });
    return n;
  }
  window.__mfit = apply;
  function later(){ setTimeout(apply, 250); setTimeout(apply, 1200); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', later);
  else later();
  window.addEventListener('load', later);
})();
</script>
"""


def main():
    html = SRC.read_text(encoding="utf-8")
    if "mobile-fit" in html:
        print("源文件已带 mobile-fit 标记，跳过注入")
        return
    assert "</head>" in html and "</body>" in html
    html = html.replace("</head>", CSS + "</head>", 1)
    html = html.replace("</body>", JS + "</body>", 1)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print("wrote", OUT / "index.html", len(html))


if __name__ == "__main__":
    main()
