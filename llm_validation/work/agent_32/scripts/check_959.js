// stdlib-only: verifies claims for rank 959
const r={data:{items:{'1man':{'312favorites':{'155description':{color:'red',price:2.76666}}}}}};
const d=r.data.items['1man']['312favorites']['155description'];
console.log('bracket',d.color);
const {color,price}=r.data.items["1man"]["312favorites"]["155description"];
console.log('destructure',color,price,'dq ok');
try{ new Function('return ({a:1}).1a'); console.log('dot ok?!'); }catch(e){console.log('dot digit-key:',e.name)}
try{ r.data.items.get('1man'); }catch(e){console.log('.get:',e.name)}
try{ new Function("return ({'1':1})[1]"); console.log('numeric-index bracket ok'); }catch(e){console.log(e.name)}
