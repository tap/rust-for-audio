const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch({ executablePath: "/usr/bin/chromium" });
  try {
    const page = await browser.newPage({viewport: {width:1280, height:1024}});
    const assets = ["index.html", "editor.js", "style.css", "probe.js", "model.js"];
    const output = process.env.F07_SCREENSHOTS;
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", m => {if (m.type()==="error") errors.push(m.text())});
    await page.route("**/*", async route => {
      const url = new URL(route.request().url());
      const name = url.pathname.slice(1);
      if (url.origin === "http://localhost" && assets.includes(name))
        await route.fulfill({ path: __dirname + "/" + name });
      else await route.abort();
    });
    await page.goto("http://localhost/index.html");
    if (output) await page.screenshot({path: output + "/f07-smoke.png"});
    assert.deepEqual(errors,[]);
    const key = k => page.keyboard.press(k);
    const focus = () => page.locator(":focus").getAttribute("id");
    for (let i=0; i<4; i++) await key("Tab");
    assert.equal(await focus(),"stage4");
    await key("Enter");
    for (let i=0; i<6; i++) await key("Tab");
    assert.equal(await focus(),"kind");
    await key("End");
    await key("Tab");
    await key("Enter");
    assert.match(await page.locator("#status").textContent(), /width #4 Out .*tone #5 In/);
    await key("Shift+Tab");
    await key("Home");
    await key("Tab");
    await key("Enter");
    assert.equal(await focus(),"stage4");
    for (let i=0; i<4; i++) await key("Shift+Tab");
    assert.equal(await focus(),"undo");
    await key("Enter");
    assert.equal(await focus(),"stage4");
    assert.match(await page.locator("#selection").textContent(), /Drive/);
    await page.click("#stall");
    await page.selectOption("#rate","44100");
    assert.equal(await page.locator("#wave").getAttribute("points"),"");
    await page.click("#stall");
    assert.equal(await page.locator("#window").textContent(),"5.80 ms window");
    await page.click("#stage2");
    await page.click("#swap");
    assert.match(await page.inputValue("#source"),/parallel<\(gain/);
    await page.setViewportSize({width:390,height:850});
    assert.equal(await page.locator(".board").evaluate(b => b.scrollWidth === b.clientWidth), true);
    if (output) await page.screenshot({path: output + "/f07-mobile.png",fullPage:true});
    assert.deepEqual(errors,[]);
    console.log("Browser smoke passed");
  } finally { await browser.close(); }
})();
