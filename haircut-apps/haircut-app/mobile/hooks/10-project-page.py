# The Flutter project ZIP is not embedded in this build (src/generated/zipData.ts is empty),
# so the «پروژه اندروید» download button would silently produce a 0-byte file in the APK.
# In the installed app that route becomes an honest pointer instead of a broken button.
import pathlib

www = pathlib.Path(root) / 'www'
index = www / 'index.html'
html = index.read_text(encoding='utf-8')
banner = (
    "<script>window.__WH_APK__=true;"
    "document.addEventListener('click',function(e){"
    "var t=e.target&&e.target.closest?e.target.closest('[data-project-download]'):null;"
    "if(t){e.preventDefault();"
    "var box=document.createElement('div');"
    "box.setAttribute('role','status');"
    "box.textContent='فایل ZIP پروژه در این نسخهٔ نصب‌شده همراه نیست؛ از بستهٔ تحویل پروژه (نسخهٔ وب) دریافت کنید.';"
    "box.style.cssText='position:fixed;inset-inline:16px;bottom:88px;z-index:9999;background:#1e293b;color:#fff;padding:12px 14px;border-radius:14px;font:600 13px Vazirmatn,sans-serif;text-align:center';"
    "document.body.appendChild(box);setTimeout(function(){box.remove()},4200);}"
    "},true);</script>"
)
if '__WH_APK__' not in html:
    html = html.replace('</body>', banner + '</body>')
    index.write_text(html, encoding='utf-8')
print('project-page hook applied')
