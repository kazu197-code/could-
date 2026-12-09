"""アプリの動作確認（検索と廃棄時期の計算）。
使い方: pip install playwright && python -m playwright install chromium && python tests/test_app.py
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
FAILS = []

def check(label, got, want):
    ok = want in got
    print(("OK  " if ok else "NG  ") + f"{label}: {got[:60]!r}")
    if not ok:
        FAILS.append(label)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "index.html").as_uri())

    check("非公式の表示", pg.inner_text("header"), "非公式・参考用です")
    pg.fill("#q", "選任届")
    check("検索 選任届", pg.locator("#list .item .nm").first.inner_text(), "防火・防災管理者選解任届出書")
    pg.fill("#q", "是正")
    check("検索 是正", pg.locator("#list .item .nm").first.inner_text(), "是正（計画）報告書")

    # 令和6年度ファイル基準表に合わせた確認
    pg.fill("#q", "査察計画")
    check("コード 査察計画綴", pg.locator("#list .item").first.inner_text(), "VV209050-013")
    pg.fill("#q", "操法")
    check("屋内消火栓操法大会 10年", pg.locator("#list .item").first.inner_text(), "10年")
    pg.fill("#q", "第48条除く")
    check("条例関係文書（旧い名前でも探せる）", pg.locator("#list .item .nm").first.inner_text(), "松戸市火災予防条例関係文書")
    pg.fill("#q", "タンク検査")
    check("タンク検査申請書綴", pg.locator("#list .item").first.inner_text(), "VV2090A0-001")

    pg.fill("#q", "選任届"); pg.locator("#list .item").first.click()
    check("②の最初は台帳から抜いた日", pg.inner_text("#modeSeg button.on"), "台帳から抜いた日")
    pg.click("#inSeg button[data-i=fy]")
    opts = pg.eval_on_selector_all("#fyIn option", "os=>os.map(o=>+o.value)")
    import datetime as _dt
    _t = _dt.date.today(); cur = _t.year if _t.month >= 4 else _t.year - 1
    check("抜いた日の年度は30年先（上）〜今年度（下）", "OK" if opts == list(range(cur + 30, cur - 1, -1)) and pg.input_value("#fyIn") != "" else f"{opts[:3]}…{opts[-2:]}", "OK")
    pg.click("#modeSeg button[data-m=kan]")
    opts2 = pg.eval_on_selector_all("#fyIn option", "os=>os.map(o=>+o.value)")
    check("綴じない書類は過去も選べる", "OK" if min(opts2) <= 1989 and opts2[0] > opts2[-1] else str(opts2[:3]), "OK")
    pg.click("#modeSeg button[data-m=nuki]")
    pg.select_option("#fyIn", "2027")
    check("R9年度・3年", pg.inner_text("#res .big"), "R13年4月")
    pg.select_option("#nYears", "5")
    check("R9年度・5年", pg.inner_text("#res .big"), "R15年4月")
    pg.click("#inSeg button[data-i=date]")
    pg.fill("#dIn", "2027-03-15"); pg.dispatch_event("#dIn", "change")
    check("2027/3/15（R8年度）・5年", pg.inner_text("#res .big"), "R14年4月")
    pg.select_option("#kubun", "cy"); pg.select_option("#nYears", "30")
    check("2027年（暦年）・30年", pg.inner_text("#res .big"), "R40年1月")

    pg.click("nav button[data-tab=t3]")
    pg.select_option("#fyNow", "2026")
    t = pg.inner_text("#nowRes")
    check("R8年度 3年", t, "R4年度以前")
    check("R8年度 5年", t, "R2年度以前")
    check("R8年度 10年", t, "H27年度以前")

    # 年数ボタン
    pg.click("nav button[data-tab=t1]"); pg.fill("#q", "")
    for y in pg.eval_on_selector_all("#ySeg button", "bs=>bs.map(b=>+b.dataset.y).filter(Boolean)"):
        pg.click(f"#ySeg button[data-y='{y}']")
        ys = set(pg.eval_on_selector_all("#list .item .yrs", "es=>es.map(e=>e.innerText)"))
        check(f"年数ボタン {y}年", "OK" if ys == {f"{y}年"} else str(ys), "OK")
    pg.click("#ySeg button[data-y='3']"); pg.fill("#q", "選任届")
    check("年数ボタン＋検索", pg.locator("#list .item .nm").first.inner_text(), "防火・防災管理者選解任届出書")
    pg.fill("#q", ""); pg.click("#ySeg button[data-y='0']")
    check("すべてに戻す", pg.inner_text("#list .muted"), "全")

    # 全160件・分類ボタン
    pg.click("nav button[data-tab=t1]"); pg.fill("#q", ""); pg.click("#ySeg button[data-y='0']")
    n_all = pg.evaluate("D.filter(d=>!d.del).length")
    check("書類は160件", str(n_all), "160")
    for g, want in [("予防", 100), ("警防", 31), ("総務", 29)]:
        pg.click(f"#gSeg button[data-g='{g}']")
        gs = set(pg.eval_on_selector_all("#list .item .cd", "es=>es.map(e=>e.innerText.split('　')[0])"))
        cnt = pg.evaluate(f"D.filter(d=>!d.del&&d.g==='{g}').length")
        check(f"分類 {g}", "OK" if gs == {g} and cnt == want else f"{gs} {cnt}", "OK")
    pg.click("#gSeg button[data-g='']")
    pg.fill("#q", "火災調査報告書")
    check("検索 火災調査報告書", pg.locator("#list .item").first.inner_text(), "VV209090-002")
    pg.fill("#q", "受援計画")
    check("検索 警防 受援計画 30年", pg.locator("#list .item").first.inner_text(), "30年")
    pg.fill("#q", "")
    check("年数ボタンに1年", pg.inner_text("#ySeg"), "1年")
    pg.click("#ySeg button[data-y='1']")
    check("1年の書類", pg.locator("#list .item .yrs").first.inner_text(), "1年")
    pg.click("#ySeg button[data-y='0']")
    pg.click("nav button[data-tab=t3]"); pg.select_option("#gNow", "警防")
    t = pg.inner_text("#nowRes")
    check("③ 分類で絞る", "OK" if "受援計画" in t and "査察計画綴" not in t else t[:80], "OK")
    pg.select_option("#gNow", "")
    pg.click("nav button[data-tab=t1]")

    # スワイプでタブを移る
    def swipe(dx, dy=0):
        pg.evaluate("""([dx,dy])=>{
          const el=document.querySelector('main');
          const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});
          el.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[mk(200,400)],changedTouches:[mk(200,400)]}));
          el.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[mk(200+dx,400+dy)]}));
        }""", [dx, dy])
        return pg.locator("nav button.on").get_attribute("data-tab")
    pg.click("nav button[data-tab=t1]")
    check("左スワイプ ①→②", swipe(-50), "t2")
    check("左スワイプ ②→③", swipe(-50), "t3")
    check("左スワイプ ③のまま", swipe(-50), "t3")
    check("右スワイプ ③→②", swipe(60), "t2")
    check("縦スクロールでは移らない", swipe(-45, 120), "t2")
    check("小さい動きでは移らない", swipe(-20), "t2")

    # インストール用の設定
    import json
    man = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    sizes = {i["sizes"] for i in man["icons"]}
    check("マニフェスト マーク192/512", "あり" if {"192x192", "512x512"} <= sizes else "なし", "あり")
    check("マニフェスト マークのファイル", "あり" if all((ROOT / i["src"]).exists() for i in man["icons"]) else "なし", "あり")
    check("マニフェスト 表示", man["display"], "standalone")
    check("index.html にマニフェスト", pg.get_attribute("link[rel=manifest]", "href") or "", "manifest.json")

    check("JSエラーなし", "なし" if not errs else ";".join(errs), "なし")
    b.close()

if FAILS:
    print("失敗:", FAILS); sys.exit(1)
print("すべてOK")
