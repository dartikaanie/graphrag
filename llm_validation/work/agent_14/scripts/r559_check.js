// Pure-Node check: reject() does not stop the executor; later resolve/reject ignored.
const log=[];
const p=new Promise((resolve,reject)=>{
  reject(new Error('first'));
  log.push('after reject runs');
  resolve('second');
  reject(new Error('third'));
});
p.then(v=>log.push('resolved '+v),e=>log.push('rejected '+e.message)).then(()=>{console.log(JSON.stringify(log));});
