# Link "Agende seu diagnóstico gratuito de gestão" na tela final (Playwright, dados sintéticos).
# Rodar: python test_agenda.py  (ou python3). Servidor local em 127.0.0.1; config.js substituído;
# POST do lead interceptado (nunca o endpoint real). Ordem documentada: utm_source, utm_campaign, utm_content.
import json, subprocess, sys, time, os
from urllib.parse import quote
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8768
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"], cwd=HERE,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
ROOT = f"http://127.0.0.1:{PORT}/"
EP = "http://lead.test/exec"; AG = "https://agenda.exemplo.test"
TEXTO = "Agende seu diagnóstico gratuito de gestão"
enc = lambda v: quote(v, safe="-_.!~*'()")  # = encodeURIComponent

def page(p, agenda=AG, leads=None):
    b = p.chromium.launch(); pg = b.new_page()
    pg.add_init_script("localStorage.setItem('nv_consent','denied')")  # banner de cookies fora do caminho
    cfg = {"ENDPOINT_URL": EP, "WHATSAPP_NUMBER": "5500000000000"}
    if agenda is not None: cfg["AGENDA_DIAGNOSTICO_URL"] = agenda
    pg.route("**/config.js", lambda r: r.fulfill(content_type="application/javascript", body="window.DIAG_CONFIG=%s;" % json.dumps(cfg)))
    pg.route(EP, lambda r: ((leads.append(json.loads(r.request.post_data)) if leads is not None else None), r.fulfill(body='{"status":"ok"}')))
    return b, pg

def demo(p, query, agenda=AG):
    b, pg = page(p, agenda)
    pg.goto(ROOT + "?demo=result" + query); pg.wait_for_selector(".score-card")
    n = pg.locator("#r-agenda").count()
    info = pg.evaluate("""() => { const a = document.querySelector('#r-agenda'); if (!a) return null;
      const p = a.closest('p');
      return { href: a.getAttribute('href'), text: a.textContent, target: a.target, rel: a.rel, html: a.outerHTML,
               prev: p.previousElementSibling.className, next: p.nextElementSibling.className,
               anchors: document.querySelectorAll('a#r-agenda').length }; }""")
    b.close(); return n, info

res = {}
with sync_playwright() as p:
    # 1. três UTMs (+ utm_medium e gclid que NÃO podem ir), posição depois da nota
    n, i = demo(p, "&utm_medium=cpc&utm_content=v1&gclid=TESTE123&utm_campaign=diag&utm_source=google")
    res["tres"] = i
    assert n == 1 and i["href"] == AG + "?utm_source=google&utm_campaign=diag&utm_content=v1", i
    assert i["text"] == TEXTO and i["target"] == "_blank" and i["rel"] == "noopener"
    assert i["prev"] == "score-card" and i["next"] == "hl", i  # logo depois da nota, antes de Ponto forte/Mais trava
    assert "&amp;utm_campaign" in i["html"]  # href passou por esc()

    # 2. só algumas (utm_content vazio e utm_medium presente)
    n, i = demo(p, "&utm_source=ig&utm_campaign=plano&utm_content=&utm_medium=social"); res["algumas"] = i
    assert i["href"] == AG + "?utm_source=ig&utm_campaign=plano", i

    # 3. nenhuma UTM: exatamente a base
    n, i = demo(p, "&src=instagram"); res["nenhuma"] = i
    assert i["href"] == AG, i

    # 4. escape (espaço, &, =, acento, unicode) e markup intacto
    vals = {"utm_source": "São Paulo", "utm_campaign": "campanha x&y=z", "utm_content": 'ação "🚀" <b>'}
    q = "".join(f"&{k}={enc(v)}" for k, v in vals.items())
    n, i = demo(p, q); res["escape"] = i
    exp = AG + "?" + "&".join(f"{k}={enc(v)}" for k, v in vals.items())
    assert i["href"] == exp and i["anchors"] == 1 and i["text"] == TEXTO, (i, exp)
    assert "campanha%20x%26y%3Dz" in i["href"] and "S%C3%A3o%20Paulo" in i["href"]

    # 5. constante vazia ou ausente: link não renderizado
    assert demo(p, "&utm_source=g", agenda="")[0] == 0
    assert demo(p, "&utm_source=g", agenda=None)[0] == 0
    res["vazia"] = "sem link"

    # 6. fluxo completo com dados fictícios preenchidos: href sem dado do lead
    leads = []; b, pg = page(p, leads=leads)
    pg.goto(ROOT + "?utm_source=teste&utm_medium=cpc&utm_campaign=quiz_agenda&utm_content=fluxo&gclid=GCLIDTESTE&src=instagram")
    pg.wait_for_selector("#start"); pg.click("#start")
    for _ in range(15): pg.locator(".opt").nth(2).click(); pg.wait_for_timeout(260)
    pg.fill("#nome", "Dra. Fulana Ficticia"); pg.fill("#clinica", "Clinica Inventada"); pg.fill("#especialidade", "Dermatologia")
    pg.type("#whatsapp", "11912345678"); pg.check("#lgpd"); pg.click("#send")
    pg.wait_for_selector("#r-agenda"); pg.wait_for_timeout(400)
    href = pg.get_attribute("#r-agenda", "href"); nota = pg.text_content(".ring .val b")
    order = pg.evaluate("[...document.querySelectorAll('.score-card, #r-agenda, .hl')].map(e => e.id || e.className)")
    text = pg.text_content("#r-agenda"); b.close()
    res["fluxo"] = {"href": href, "nota": nota, "ordem": order, "leads_interceptados": len(leads)}
    assert href == AG + "?utm_source=teste&utm_campaign=quiz_agenda&utm_content=fluxo", href
    assert text == TEXTO and order == ["score-card", "r-agenda", "hl"], order
    low = href.lower()
    for proibido in ("fulana", "ficticia", "inventada", "dermatologia", "11912345678", "912345678", "utm_medium", "cpc",
                     "gclid", "nome", "whatsapp", "clinica", "nota", "faixa", "src=", "instagram", "@"):
        assert proibido not in low, proibido
    assert ("=" + nota) not in href and len(leads) == 1  # nota fora do href; lead só no endpoint falso

    for k, v in res.items(): print("==", k); print(json.dumps(v, ensure_ascii=False, indent=1))
    print("TODOS OS ASSERTS OK")
srv.terminate()
