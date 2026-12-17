const {chromium} = require(process.argv[2] || "playwright-core");
const assert = require("node:assert/strict");
const path = require("node:path");
const base = process.argv[3] || require("node:url").pathToFileURL(path.resolve("index.html")).href;
(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH});
  try {
    for (const width of [1280, 360]) {
      const p = await browser.newPage({viewport: {width, height: 768}, colorScheme:"light"});
      p.setDefaultTimeout(7000);
      const errors = [];
      p.on("pageerror", e => errors.push(e.message));
      p.on("response", r => {if(r.status()>=400) errors.push(r.url())});
      const click = async s => {
        await p.locator(".theme-toggle").waitFor();
        await p.locator(s).click();
      };
      const menu = async () => {if (!(await p.locator("#sidebar").isVisible())) await click(".menu-toggle")};
      await p.goto(base);
      await click("[data-set-lang=es]");
      assert.equal(await p.locator(".theme-toggle").innerText(), "Modo oscuro");
      await click(".theme-toggle");
      assert.equal(await p.locator(".theme-toggle").innerText(), "Modo claro");
      await click(".theme-toggle");
      for(const slide of await p.locator(".hero:visible .slide").all()){
        await slide.click();
        assert.equal(await slide.getAttribute("data-full"),await p.locator(".hero:visible .portada").getAttribute("src"));
        await p.locator(".hero:visible .portada").evaluate(img=>img.decode());
      }
      await menu();
      await click(".menu-toggle");
      assert.equal(await p.locator("#sidebar").isVisible(),false);
      await menu();
      const routes = await p.locator("#sidebar a").evaluateAll(links => links.map(a=>a.href));
      assert.equal(routes.length,19);
      for(const url of routes) {
        await menu();
        if (url.match(/(final|credits|project).html/) && !await p.locator("details.documents").evaluate(d=>d.open)) await click(".documents summary");
        await p.locator('#sidebar a[href$="' + url.split("/").pop() + '"]').click();
        await p.waitForURL(url);
        for (const lang of ["en","es"]) {
          await click("[data-set-lang="+lang+"]");
          assert.equal(await p.locator("html").getAttribute("lang"),lang);
          assert.equal(await p.locator("main h1:visible").count(),1,url);
          assert(await p.evaluate(()=>document.documentElement.scrollWidth <= innerWidth),url);
          assert(await p.evaluate(()=>document.querySelector(".navbar").scrollWidth <= innerWidth),url);
        }
      }
      console.log(width,"19 routes OK");
      await click(".inicio");
      await click(".chapters:visible a[href$='introduction.html']");
      await click(".chapter-nav:visible .next");
      await click(".chapter-nav:visible .prev");
      await menu();
      await p.locator(".chapter-list a").last().click();
      await click(".edition-link a:visible");
      assert(p.url().endsWith("#es-96"),p.url());
      await click("[data-set-lang=en]");
      assert(p.url().endsWith("#en-92"),p.url());
      await click("[data-set-lang=es]");
      await menu();
      await click("#sidebar a[href$='glossary.html']");
      const search = p.locator("input:visible");
      await search.fill("xxxxxzzz");
      assert.equal(await p.locator(".glossary-entry:visible").count(),0);
      for(const letter of await p.locator("[data-glossary-block]:visible [data-letter]").all()){
        await letter.click();
        assert(await p.locator(".glossary-entry:visible").count()>0,await letter.innerText());
      }
      await search.fill("abwehr");
      assert(await p.locator(".glossary-entry:visible").count()>0);
      await menu();
      await click("#sidebar a[href$='illustrations.html']");
      const albums = await p.locator("[data-filter]").all();
      assert.equal(albums.length,15);
      for (const album of albums.reverse()){
        await click(".albums summary");
        await album.click();
        const key = await album.getAttribute("data-filter");
        const visible = await p.locator(".photo-card:visible").evaluateAll(cards=>cards.map(c=>c.dataset.album));
        assert(key==="*" ? visible.length===242 : visible.length>0 && visible.every(k=>k===key));
      }
      await p.locator(".photo-card").first().click();
      const src = () => p.locator("#lightbox-img").getAttribute("src");
      const first = await src();
      await click(".lightbox__next");
      assert.notEqual(await src(),first);
      await click(".lightbox__prev");
      assert.equal(await src(),first);
      await p.keyboard.press("ArrowRight");
      assert.notEqual(await src(),first);
      await click(".lightbox__close");
      await p.locator(".photo-card").first().click();
      await p.keyboard.press("Escape");
      assert.equal(await p.locator("dialog").isVisible(),false);
      assert.deepEqual(errors,[]);
      console.log(width,"controls OK");
      await p.close();
    }
  } finally {await browser.close()}
})().catch(e=>{ console.error(e);process.exitCode=1; });
