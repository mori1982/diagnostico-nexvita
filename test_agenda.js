// Testes da URL do link de agenda (agendaUrl em app.js). Sem dependências, sem rede.
// Rodar: node --test test_agenda.js
// Ordem documentada dos parâmetros: utm_source, utm_campaign, utm_content (sempre nesta ordem).
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

function loadApp() {
  const module = { exports: {} };
  const el = { innerHTML: "", focus() {}, querySelector: () => el, querySelectorAll: () => [] };
  const sandbox = {
    module, console, URLSearchParams,
    window: { scrollTo() {} },
    document: { querySelector: () => el, referrer: "" },
    location: { search: "", hostname: "test" },
    fetch: () => new Promise(() => {}),
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "app.js"), "utf8"), sandbox, { filename: "app.js" });
  return module.exports;
}
const { agendaUrl } = loadApp();
const BASE = "https://agenda.exemplo.test";

test("três UTMs: ordem estável source, campaign, content", () => {
  assert.equal(agendaUrl(BASE, "?utm_content=v1&utm_campaign=diag&utm_source=google"),
    BASE + "?utm_source=google&utm_campaign=diag&utm_content=v1");
});

test("só algumas UTMs: ausentes e vazias não entram", () => {
  assert.equal(agendaUrl(BASE, "?utm_source=ig&utm_campaign=plano"), BASE + "?utm_source=ig&utm_campaign=plano");
  assert.equal(agendaUrl(BASE, "?utm_source=ig&utm_campaign=&utm_content="), BASE + "?utm_source=ig");
  assert.equal(agendaUrl(BASE, "?utm_content=   "), BASE);
});

test("sem UTM: exatamente a base, sem ?", () => {
  assert.equal(agendaUrl(BASE, ""), BASE);
  assert.equal(agendaUrl(BASE, "?src=instagram"), BASE);
});

test("escape: espaço, &, =, acento e unicode", () => {
  const q = new URLSearchParams();
  q.set("utm_source", "São Paulo"); q.set("utm_campaign", "campanha x&y=z"); q.set("utm_content", "ação 🚀#1");
  assert.equal(agendaUrl(BASE, q),
    BASE + "?utm_source=S%C3%A3o%20Paulo&utm_campaign=campanha%20x%26y%3Dz&utm_content=a%C3%A7%C3%A3o%20%F0%9F%9A%80%231");
});

test("não repassa utm_medium, gclid nem outros campos", () => {
  const u = agendaUrl(BASE, "?utm_source=g&utm_medium=cpc&gclid=abc123&nome=Ana&whatsapp=11912345678&nota=75&src=x&fbclid=f");
  assert.equal(u, BASE + "?utm_source=g");
});

test("base vazia/ausente: string vazia (link não aparece)", () => {
  assert.equal(agendaUrl("", "?utm_source=g"), "");
  assert.equal(agendaUrl(undefined, "?utm_source=g"), "");
  assert.equal(agendaUrl(null, ""), "");
});

test("base não ganha path; se já tiver query, junta com &", () => {
  assert.equal(agendaUrl("https://agenda.exemplo.test", "?utm_source=g"), "https://agenda.exemplo.test?utm_source=g");
  assert.equal(agendaUrl("https://agenda.exemplo.test/?a=1", "?utm_source=g"), "https://agenda.exemplo.test/?a=1&utm_source=g");
});
