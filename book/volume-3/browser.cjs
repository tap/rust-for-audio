"use strict";
// ANCHOR: walkthrough
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const path = require("node:path");
(async () => {
  const browser = await chromium.launch({executablePath:"/usr/bin/chromium"});
  try {
    const page = await browser.newPage({viewport:{width:1250,height:1040}});
    const errors = [];
    page.on("pageerror",e => errors.push(e.message));
    await page.route("**/*", async route => {
      const u = new URL(route.request().url());
      const files = ["index.html","style.css","model.js","analysis.js","editor.js"];
      const file = u.pathname.slice(1);
      if (u.origin !== "http://localhost" || !files.includes(file)) return route.abort();
      return route.fulfill({path:path.join(__dirname,"desk",file)});
    });
    await page.goto("http://localhost/index.html");
    const key = k => page.keyboard.press(k);
    const click = id => page.click("#"+id);
    const text = id => page.textContent("#"+id);
    const focus = () => page.evaluate(()=>document.activeElement.id);
    async function activate(id, step="Tab") {
      for(let i=0;i<55;i++) {
        if(await focus()===id) return key("Enter");
        await key(step);
      }
      throw new Error("Unreachable button "+id);
    }
    async function keyboardSession() {
      await activate("save");
      return page.inputValue("#text");
    }
    const shot = label => process.env.FOLD_SHOTS ?
      page.screenshot({path:path.join(process.env.FOLD_SHOTS,label+".png"),fullPage:true}) : null;
    await shot("fold");
    assert.equal(await text("host"),"Local · browser");
    assert.match(await text("fftStats"),/750.00 Hz · -18.06 dBFS/);
    assert.match(await text("response"),/frame 0/);
    for(let i=0;i<3;i++) await key("Tab");
    assert.equal(await focus(),"node2");
    await key("Enter");
    for(let i=0;i<4;i++) await key("Tab");
    assert.equal(await focus(),"pair");
    await key("Enter");
    assert.match(await text("status"),/Out 2 ch → delay #3 In 1 ch/);
    assert.equal(await focus(),"node2");
    assert.equal(await text("revision"),"Revision 1");
    await activate("node1","Shift+Tab"); await activate("pair");
    assert.equal(await text("revision"),"Revision 2");
    assert.equal(await focus(),"node1");
    assert.equal(await keyboardSession(),
      "F2;R1;750;2;7.1.2.3.4.5.6;parallel<(gain(4)|delay(2)),(gain(4)|delay(2))>");
    await activate("undo");
    assert.equal(await text("revision"),"Revision 3");
    assert.equal(await focus(),"node1");
    assert.equal(await keyboardSession(),"F2;R1;750;2;1.2.3;(gain(4)|delay(2))");

    await page.reload();
    await activate("node1"); await activate("swap");
    assert.equal(await text("revision"),"Revision 2");
    const swapped=await keyboardSession();
    assert.equal(swapped,"F2;R1;750;2;1.3.2;(delay(2)|gain(4))");
    await page.reload();
    await page.dragAndDrop("#node2","#node3");
    assert.equal(await text("revision"),"Revision 2");
    await click("save");
    assert.equal(await page.inputValue("#text"),swapped);
    await click("show");
    assert.equal(await page.inputValue("#text"),"(delay(2)|gain(4))");
    await click("undo");
    await page.fill("#hz","19"); await click("tune");
    assert.match(await text("status"),/frequency/);
    await page.fill("#hz","375"); await click("tune");
    assert.match(await text("fftStats"),/375.00 Hz/);
    await click("demo");
    // Wrap a nested gain, select its new sibling, undo the wrapper.
    const nodes = page.locator("#tree button");
    const lane = await nodes.nth(1).getAttribute("id");
    await nodes.nth(2).click();
    await click("append");
    await nodes.nth(4).click();
    await click("undo");
    assert.equal(await focus(),lane);
    await nodes.first().click();
    await click("save");
    const session = await page.inputValue("#text");
    await click("swap"); await click("load");
    await click("save");
    assert.equal(await page.inputValue("#text"),session);
    await page.fill("#text","(gain(4)|)");
    await click("import");
    assert.match(await text("status"),/offset/);
    await click("show");
    assert.match(await page.inputValue("#text"),/^parallel/);
    const event = page.waitForEvent("download");
    await click("bounce");
    const download = await event;
    assert.equal(download.suggestedFilename(),"fold.wav");
    assert.equal(require("node:fs").statSync(await download.path()).size,192044);
    await page.setViewportSize({width:390,height:840});
    await shot("fold-mobile");
    assert.equal(await page.evaluate(()=>document.body.scrollWidth<=390),true);
    await page.addInitScript(() => {
        const answer = sessionStorage.getItem("mock");
        window.__TAURI__ = {core:{invoke:async (op,bytes) => {
          if (op !== "check_schema" || new TextDecoder().decode(bytes) !== "fold2/registry1")
            throw new Error("bad request");
          if (answer === "denied") throw new Error("denied");
          return answer;
        }}};
    });
    for (const result of ["matched","denied"]) {
      await page.evaluate(answer => sessionStorage.setItem("mock",answer), result);
      await page.reload();
      assert.equal(await text("host"),"Desktop · "+result);
      await click("bounce");
      assert.match(await text("status"),/unavailable/);
    }
    assert.deepEqual(errors,[]);
    console.log("Fold browser checks passed");
  } finally { await browser.close(); }
})();
// ANCHOR_END: walkthrough
