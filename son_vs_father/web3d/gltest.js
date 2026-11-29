const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage();
  await p.setContent('<canvas id=c></canvas><script>const g=document.getElementById("c").getContext("webgl2");document.title=g?("WEBGL2 OK "+g.getParameter(g.RENDERER)):"NO WEBGL";</script>');
  console.log(await p.title());
  await b.close();
})();
