// node og.js <jobs.json> : renderiza cada tarjeta OG 1200x627
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1200,height:627},deviceScaleFactor:1});
for(const [h,o] of jobs){await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:o});fs.unlinkSync(h);}
await b.close();fs.unlinkSync(process.argv[2]);})();
