const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [f,w,o] of [['bank-of-america-defenderse-de-la-ia',390,'/tmp/n1m.png'],['chile-encuesta-cep-ia-empleo',390,'/tmp/n4m.png'],['index',390,'/tmp/idx.png'],['bank-of-america-defenderse-de-la-ia',1280,'/tmp/n1w.png']]){
const p=await b.newPage({viewport:{width:w,height:844},deviceScaleFactor:1});await p.goto('file:///home/user/faro-tid-pdf/notas/2026-12-21/'+f+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);await p.screenshot({path:o,fullPage:true});await p.close();}
await b.close()})();
