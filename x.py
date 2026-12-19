#!/usr/bin/env python3
"""
Run:
    python3 x.py

Makes the honey gallery images present full screen across:
- honey-001/honey-001.html ... honey-100/honey-100.html
- admin.html
"""

import re
import json
from pathlib import Path

FULLSCREEN_CSS = """
/* ===== FULL SCREEN GALLERY ===== */
.bee-gallery-track .honey-photo{
  flex:0 0 100%;
  width:100%;
  height:clamp(360px, 70vh, 780px);
  max-height:80vh;
  object-fit:contain;
  object-position:center;
  border-radius:12px;
  border:1px solid var(--line-strong);
  display:block;
  background:#fff;
  margin:0;
  cursor:zoom-in;
}
@media(max-width:640px){
  .bee-gallery-track .honey-photo{
    height:300px;
  }
}
.gallery-fullscreen-btn{
  position:absolute;
  top:10px;
  left:10px;
  z-index:4;
  width:36px;
  height:36px;
  border-radius:10px;
  border:1px solid var(--line-strong);
  background:rgba(255,255,255,.92);
  color:var(--ink);
  font-size:1.1rem;
  font-weight:700;
  line-height:1;
  display:inline-flex;
  align-items:center;
  justify-content:center;
  cursor:pointer;
  box-shadow:0 4px 10px rgba(0,0,0,.12);
  padding:0;
}
.gallery-fullscreen-btn:hover{
  background:var(--gold);
  border-color:var(--gold);
  color:#fff;
}
.gallery-lightbox{
  position:fixed;
  inset:0;
  z-index:9999;
  background:rgba(15,12,8,.96);
  display:none;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  padding:24px;
  direction:rtl;
}
.gallery-lightbox.open{display:flex;}
.gallery-lightbox img{
  max-width:94vw;
  max-height:78vh;
  object-fit:contain;
  border-radius:12px;
  background:#111;
  box-shadow:0 20px 60px rgba(0,0,0,.65);
}
.gallery-lightbox-caption{
  margin-top:14px;
  color:#fff;
  font-family:'Cairo',sans-serif;
  font-size:1.02rem;
  font-weight:600;
  text-align:center;
  max-width:90vw;
  line-height:1.7;
}
.gallery-lightbox-close{
  position:absolute;
  top:16px;
  left:16px;
  width:44px;
  height:44px;
  border-radius:50%;
  border:1px solid rgba(255,255,255,.32);
  background:rgba(0,0,0,.55);
  color:#fff;
  font-size:1.5rem;
  line-height:1;
  cursor:pointer;
  z-index:5;
}
.gallery-lightbox-close:hover{
  background:var(--gold);
  border-color:var(--gold);
}
.gallery-lightbox-prev,
.gallery-lightbox-next{
  position:absolute;
  top:50%;
  transform:translateY(-50%);
  width:46px;
  height:46px;
  border-radius:50%;
  border:1px solid rgba(255,255,255,.35);
  background:rgba(0,0,0,.55);
  color:#fff;
  font-size:1.5rem;
  font-weight:700;
  line-height:1;
  display:inline-flex;
  align-items:center;
  justify-content:center;
  cursor:pointer;
  z-index:5;
  padding:0;
}
.gallery-lightbox-prev{right:16px;}
.gallery-lightbox-next{left:16px;}
.gallery-lightbox-prev:hover,
.gallery-lightbox-next:hover{
  background:var(--gold);
  border-color:var(--gold);
}
.gallery-lightbox-count{
  position:absolute;
  bottom:16px;
  left:50%;
  transform:translateX(-50%);
  background:rgba(0,0,0,.6);
  color:#fff;
  font-size:.82rem;
  font-weight:700;
  padding:4px 14px;
  border-radius:999px;
  direction:ltr;
}
"""

FULLSCREEN_BTN = (
    '<button type="button" class="gallery-fullscreen-btn" '
    'id="beeFullscreenBtn" aria-label="عرض ملء الشاشة" '
    'title="عرض ملء الشاشة">⛶</button>'
)

LIGHTBOX_HTML = """
<!-- FULLSCREEN LIGHTBOX -->
<div class="gallery-lightbox" id="galleryLightbox" role="dialog" aria-modal="true" aria-label="عرض الصورة ملء الشاشة">
  <button type="button" class="gallery-lightbox-close" id="lightboxClose" aria-label="إغلاق">✕</button>
  <button type="button" class="gallery-lightbox-prev" id="lightboxPrev" aria-label="السابق">‹</button>
  <button type="button" class="gallery-lightbox-next" id="lightboxNext" aria-label="التالي">›</button>
  <img id="lightboxImg" src="" alt="">
  <div class="gallery-lightbox-caption" id="lightboxCaption"></div>
  <div class="gallery-lightbox-count" id="lightboxCount"></div>
</div>
"""

FULLSCREEN_JS = r"""// Multi-image gallery + fullscreen lightbox (per-image caption)
(function () {
  const lightbox = document.getElementById('galleryLightbox');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxCaption = document.getElementById('lightboxCaption');
  const lightboxCount = document.getElementById('lightboxCount');
  const lightboxClose = document.getElementById('lightboxClose');
  const lightboxPrev = document.getElementById('lightboxPrev');
  const lightboxNext = document.getElementById('lightboxNext');

  let activeGallery = null;
  let activeImgs = [];
  let activeCaptionEl = null;
  let activeFallbackCaption = '';
  let activeIdx = 0;

  function getCaption(img, fallback) {
    return (img && img.getAttribute('data-caption')) || fallback || (img && img.getAttribute('alt')) || '';
  }

  function applyMainCaption() {
    if (activeCaptionEl && activeImgs[activeIdx]) {
      activeCaptionEl.textContent = getCaption(activeImgs[activeIdx], activeFallbackCaption);
    }
  }

  function updateLightbox() {
    const img = activeImgs[activeIdx];
    if (!img) return;
    lightboxImg.src = img.currentSrc || img.src;
    lightboxImg.alt = img.alt || '';
    lightboxCaption.textContent = getCaption(img, activeFallbackCaption);
    lightboxCount.textContent = (activeIdx + 1) + ' / ' + activeImgs.length;
  }

  function openLightbox(gallery, idx) {
    activeGallery = gallery;
    const track = gallery.querySelector('.bee-gallery-track');
    activeImgs = Array.from(track.querySelectorAll('img'));
    const wrapEl = gallery.closest('.bee-photo-wrap') || document;
    activeCaptionEl = wrapEl.querySelector('.bee-photo-caption') || document.querySelector('.bee-photo-caption');
    activeFallbackCaption = activeCaptionEl ? activeCaptionEl.textContent.trim() : '';
    activeIdx = Math.max(0, Math.min(activeImgs.length - 1, idx));
    updateLightbox();
    lightbox.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeLightbox() {
    lightbox.classList.remove('open');
    document.body.style.overflow = '';
  }

  function stepLightbox(delta) {
    if (!activeImgs.length) return;
    activeIdx = (activeIdx + delta + activeImgs.length) % activeImgs.length;
    updateLightbox();
    if (activeGallery) {
      const track = activeGallery.querySelector('.bee-gallery-track');
      if (track) {
        track.style.transform = 'translateX(-' + (activeIdx * 100) + '%)';
        const count = activeGallery.querySelector('.bee-gallery-count');
        if (count) count.textContent = (activeIdx + 1) + ' / ' + activeImgs.length;
      }
      applyMainCaption();
    }
  }

  document.querySelectorAll('.bee-gallery').forEach(function (gallery) {
    if (gallery.dataset.galleryInit === '1') return;
    gallery.dataset.galleryInit = '1';

    const track = gallery.querySelector('.bee-gallery-track');
    if (!track) return;
    const imgs = Array.from(track.querySelectorAll('img'));
    let idx = 0;

    const wrapEl = gallery.closest('.bee-photo-wrap') || document;
    const captionEl = wrapEl.querySelector('.bee-photo-caption') || document.querySelector('.bee-photo-caption');
    const fallbackCaption = captionEl ? captionEl.textContent.trim() : '';

    function applyCaption() {
      if (captionEl && imgs[idx]) captionEl.textContent = getCaption(imgs[idx], fallbackCaption);
    }

    if (imgs.length <= 1) {
      gallery.classList.remove('multi');
      applyCaption();
    } else {
      gallery.classList.add('multi');
      const prev = gallery.querySelector('.gallery-prev');
      const next = gallery.querySelector('.gallery-next');
      const count = gallery.querySelector('.bee-gallery-count');

      function update() {
        track.style.transform = 'translateX(-' + (idx * 100) + '%)';
        if (count) count.textContent = (idx + 1) + ' / ' + imgs.length;
        applyCaption();
      }

      if (prev) prev.addEventListener('click', () => { idx = (idx - 1 + imgs.length) % imgs.length; update(); });
      if (next) next.addEventListener('click', () => { idx = (idx + 1) % imgs.length; update(); });
      update();
    }

    imgs.forEach((img, i) => {
      img.style.cursor = 'zoom-in';
      img.addEventListener('click', () => openLightbox(gallery, i));
    });

    const fsBtn = gallery.querySelector('.gallery-fullscreen-btn');
    if (fsBtn) {
      fsBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        openLightbox(gallery, idx);
      });
    }
  });

  if (lightbox) {
    lightboxClose.addEventListener('click', closeLightbox);
    lightboxPrev.addEventListener('click', () => stepLightbox(-1));
    lightboxNext.addEventListener('click', () => stepLightbox(1));
    lightbox.addEventListener('click', (e) => {
      if (e.target === lightbox) closeLightbox();
    });
    document.addEventListener('keydown', (e) => {
      if (!lightbox.classList.contains('open')) return;
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft') stepLightbox(-1);
      if (e.key === 'ArrowRight') stepLightbox(1);
    });
  }
})();"""


def patch_honey_page(path: Path) -> None:
    html = path.read_text(encoding="utf-8")

    mcap = re.search(r'<div class="bee-photo-caption">(.*?)</div>', html, re.S)
    fallback_caption = ""
    if mcap:
        fallback_caption = re.sub(r"<[^>]+>", "", mcap.group(1))
        fallback_caption = (
            fallback_caption.replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&quot;", '"')
            .replace("&#39;", "'")
            .strip()
        )
    fallback_attr = (
        fallback_caption.replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    def add_caption(match):
        tag = match.group(0)
        if "data-caption=" in tag or "honey-photo" not in tag:
            return tag
        return tag[:-1].rstrip() + f' data-caption="{fallback_attr}">'

    html = re.sub(r"<img[^>]*>", add_caption, html)

    if "gallery-lightbox{" not in html:
        html = html.replace("</style>", FULLSCREEN_CSS + "\n</style>", 1)

    if "gallery-fullscreen-btn" not in html:
        html = re.sub(
            r'(<button[^>]*class="gallery-arrow gallery-prev")',
            FULLSCREEN_BTN + r"\n          \1",
            html,
            count=1,
        )

    if 'id="galleryLightbox"' not in html:
        html = html.replace("</body>", LIGHTBOX_HTML + "\n</body>", 1)

    if "// Multi-image gallery" in html:
        if "// Arrow slider logic" in html:
            html = re.sub(
                r"// Multi-image gallery.*?(?=// Arrow slider logic)",
                FULLSCREEN_JS + "\n\n",
                html,
                count=1,
                flags=re.S,
            )
        else:
            html = re.sub(
                r"// Multi-image gallery.*?(?=</script>)",
                FULLSCREEN_JS + "\n\n",
                html,
                count=1,
                flags=re.S,
            )
    else:
        html = html.replace("// Arrow slider logic", FULLSCREEN_JS + "\n\n// Arrow slider logic")

    path.write_text(html, encoding="utf-8")


def patch_admin_page(path: Path) -> None:
    html = path.read_text(encoding="utf-8")

    admin_css = """
/* ===== ADMIN THUMBNAIL FULLSCREEN ===== */
.image-item img{cursor:zoom-in;}
.admin-lightbox{
  position:fixed;inset:0;z-index:9999;background:rgba(15,12,8,.96);
  display:none;flex-direction:column;align-items:center;justify-content:center;padding:24px;
}
.admin-lightbox.open{display:flex;}
.admin-lightbox img{
  max-width:94vw;max-height:78vh;object-fit:contain;border-radius:12px;background:#111;
  box-shadow:0 20px 60px rgba(0,0,0,.65);
}
.admin-lightbox .cap{
  color:#fff;margin-top:12px;font-family:'Cairo',sans-serif;text-align:center;
  max-width:90vw;font-size:1rem;font-weight:600;
}
.admin-lightbox .close{
  position:absolute;top:16px;left:16px;width:44px;height:44px;border-radius:50%;
  border:1px solid rgba(255,255,255,.35);background:rgba(0,0,0,.55);color:#fff;
  font-size:1.4rem;line-height:1;cursor:pointer;
}
.admin-lightbox .close:hover{background:var(--gold);}
"""

    if ".admin-lightbox{" not in html:
        html = html.replace("</style>", admin_css + "\n</style>", 1)

    admin_lightbox_html = """
<div class="admin-lightbox" id="adminLightbox" role="dialog" aria-modal="true" aria-label="عرض الصورة ملء الشاشة">
  <button type="button" class="close" id="adminLightboxClose" aria-label="إغلاق">✕</button>
  <img id="adminLightboxImg" src="" alt="">
  <div class="cap" id="adminLightboxCap"></div>
</div>
"""

    if 'id="adminLightbox"' not in html:
        html = html.replace(
            '<div class="toast" id="toast"></div>',
            '<div class="toast" id="toast"></div>\n' + admin_lightbox_html,
            1,
        )

    admin_lightbox_js = """
    // Admin thumbnail fullscreen preview
    (function(){
      const adminLightbox = document.getElementById('adminLightbox');
      const adminLightboxImg = document.getElementById('adminLightboxImg');
      const adminLightboxCap = document.getElementById('adminLightboxCap');
      const adminLightboxClose = document.getElementById('adminLightboxClose');
      if(!adminLightbox) return;

      const imagesWrap = document.getElementById('imagesWrap');
      if(imagesWrap){
        imagesWrap.addEventListener('click', function(e){
          const imgEl = e.target.closest('.image-item img');
          if(!imgEl) return;
          const item = imgEl.closest('.image-item');
          const idx = Number(item.dataset.i);
          const imgData = state.images[idx];
          if(!imgData) return;
          adminLightboxImg.src = getPreviewUrl(imgData);
          adminLightboxImg.alt = imgData.alt || '';
          adminLightboxCap.textContent = imgData.caption || imgData.alt || '';
          adminLightbox.classList.add('open');
        });
      }

      if(adminLightboxClose){
        adminLightboxClose.addEventListener('click', function(){ adminLightbox.classList.remove('open'); });
      }
      adminLightbox.addEventListener('click', function(e){
        if(e.target === adminLightbox) adminLightbox.classList.remove('open');
      });
      document.addEventListener('keydown', function(e){
        if(e.key === 'Escape') adminLightbox.classList.remove('open');
      });
    })();
"""

    if "adminLightboxImg" not in html:
        html = html.replace("bindEvents();", "bindEvents();\n" + admin_lightbox_js, 1)

    if "gallery-fullscreen-btn" not in html:
        html = html.replace(
            '<button type="button" class="gallery-arrow gallery-prev" id="beePrev"',
            '<button type="button" class="gallery-fullscreen-btn" id="beeFullscreenBtn" aria-label="عرض ملء الشاشة" title="عرض ملء الشاشة">⛶</button>\n          <button type="button" class="gallery-arrow gallery-prev" id="beePrev"',
            1,
        )

    css_json = json.dumps(FULLSCREEN_CSS, ensure_ascii=False)
    lightbox_json = json.dumps(LIGHTBOX_HTML, ensure_ascii=False)
    js_json = json.dumps(FULLSCREEN_JS, ensure_ascii=False)

    new_ensure = (
        "function ensureGalleryAssets(doc){\n"
        "    if(!doc.getElementById('bee-gallery-style')){\n"
        "      const st = doc.createElement('style');\n"
        "      st.id = 'bee-gallery-style';\n"
        f"      st.textContent = {css_json};\n"
        "      doc.head.appendChild(st);\n"
        "    }\n\n"
        "    doc.querySelectorAll('.bee-gallery').forEach(function(gallery){\n"
        "      if(!gallery.querySelector('.gallery-fullscreen-btn')){\n"
        "        const btn = doc.createElement('button');\n"
        "        btn.type = 'button';\n"
        "        btn.className = 'gallery-fullscreen-btn';\n"
        "        btn.id = 'beeFullscreenBtn';\n"
        "        btn.setAttribute('aria-label', 'عرض ملء الشاشة');\n"
        "        btn.title = 'عرض ملء الشاشة';\n"
        "        btn.textContent = '⛶';\n"
        "        const prev = gallery.querySelector('.gallery-prev');\n"
        "        if(prev) gallery.insertBefore(btn, prev);\n"
        "        else gallery.appendChild(btn);\n"
        "      }\n"
        "    });\n\n"
        "    if(!doc.getElementById('galleryLightbox')){\n"
        f"      const wrap = doc.createElement('div');\n"
        f"      wrap.innerHTML = {lightbox_json};\n"
        "      if(wrap.firstElementChild) doc.body.appendChild(wrap.firstElementChild);\n"
        "    }\n\n"
        "    let sc = doc.getElementById('bee-gallery-script');\n"
        "    if(!sc){\n"
        "      sc = doc.createElement('script');\n"
        "      sc.id = 'bee-gallery-script';\n"
        "      doc.body.appendChild(sc);\n"
        "    }\n"
        f"    sc.textContent = {js_json};\n"
        "  }\n"
    )

    pat = re.compile(
        r"function ensureGalleryAssets\(doc\)\{.*?(?=\n\s*// ---------- Build updated HTML ----------)",
        re.S,
    )
    if pat.search(html):
        html = pat.sub(lambda _m: new_ensure, html, count=1)
    else:
        html = html.replace(
            "// ---------- Build updated HTML ----------",
            new_ensure + "\n  // ---------- Build updated HTML ----------",
            1,
        )

    path.write_text(html, encoding="utf-8")


def main():
    honey_updated = 0
    for i in range(1, 101):
        num = f"{i:03d}"
        p = Path(f"honey-{num}/honey-{num}.html")
        if not p.exists():
            print("Missing:", p)
            continue
        patch_honey_page(p)
        honey_updated += 1
        print("Fullscreen gallery updated:", p)

    admin_path = Path("admin.html")
    if admin_path.exists():
        patch_admin_page(admin_path)
        print("Fullscreen gallery updated: admin.html")
    else:
        print("admin.html not found (skipped)")

    print(f"\nDone: {honey_updated} honey pages + admin.html patched for fullscreen gallery.")


if __name__ == "__main__":
    main()