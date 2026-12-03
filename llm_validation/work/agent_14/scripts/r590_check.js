// Pure-Node check (short timers): a then handler returning a promise delays the chain; one returning undefined does not.
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const log=[];
const a=sleep(10).then(()=>{setTimeout(()=>log.push('A inner timer'),20)});            // no return
const b=sleep(10).then(()=>new Promise(r=>setTimeout(()=>{log.push('B inner timer');r()},20))); // returns promise
Promise.all([a]).then(()=>log.push('after all[a]'));
Promise.all([b]).then(()=>log.push('after all[b]'));
setTimeout(()=>console.log(JSON.stringify(log)),100);
