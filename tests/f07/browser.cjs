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
    await page.click("#stage2");
    await page.click("#swap");
    assert.match(await page.inputValue("#source"),/parallel<\(gain/);
    assert.match(await page.textContent("#stats"), /Cancelled 1$/);
    await page.selectOption("#rate","44100");
    assert.match(await page.textContent("#stats"), /Cancelled 2$/);
    assert.equal(await page.locator("#wave").getAttribute("points"),"");
    await page.click("#stall");
    assert.equal(await page.locator("#window").textContent(),"5.80 ms window");
    await page.setViewportSize({width:390,height:850});
    assert.equal(await page.locator(".board").evaluate(b => b.scrollWidth === b.clientWidth), true);
    if (output) await page.screenshot({path: output + "/f07-mobile.png",fullPage:true});
    // Exercise browser paste rather than assigning a value past an HTML limit.
    const oversized = "gain(0)".padEnd(1024) + "!";
    const before = await page.textContent("#revision");
    await page.context().grantPermissions(["clipboard-write"], { origin: "http://localhost" });
    await page.evaluate(text => navigator.clipboard.writeText(text), oversized);
    await page.focus("#source");
    await key("Control+a");
    await key("Control+v");
    assert.equal((await page.inputValue("#source")).length, oversized.length);
    await key("Enter");
    assert.match(await page.textContent("#status"), /exceeds 1024 bytes/);
    assert.equal(await page.textContent("#revision"), before);
    await page.click("#undo");
    assert.match(await page.inputValue("#source"), /parallel<\(drive/);
    assert.deepEqual(errors,[]);
    await page.fill("#source", oversized.slice(0, 1024));
    await key("Enter");
    assert.equal(await page.inputValue("#source"), "gain(0)");
    assert.equal(await page.isDisabled("#undo"), true);
    // Test just the browser adapter. Desktop permissions are exercised separately.
    await page.addInitScript(() => {
      window.__TAURI__ = { core: { invoke: async (name, bytes) => {
        if (name !== "check_schema" || !(bytes instanceof Uint8Array) ||
            new TextDecoder().decode(bytes) !== "schema1/registry1")
          throw Error("unexpected request");
        if (location.hash === "#version") throw "unsupported schema";
        if (location.hash === "#deny") throw Error("denied");
        return "matched";
      } } };
    });
    await page.reload();
    assert.equal(await page.textContent("#environment"), "Model · Schema matched");
    await page.goto("http://localhost/index.html#version");
    await page.reload();
    assert.equal(await page.textContent("#environment"), "Model · Schema mismatch");
    await page.goto("http://localhost/index.html#deny");
    await page.reload();
    assert.equal(await page.textContent("#environment"), "Model · Host unavailable");
    assert.deepEqual(errors, []);
    console.log("Browser smoke passed");
  } finally { await browser.close(); }
})();
