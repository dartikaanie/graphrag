var a=[];let i;for(i=0;i<3;i++){a[i]=function(){return i;};}
var b=[];for(let j=0;j<3;j++){b[j]=function(){return j;};}
console.log(a.map(f=>f()).join(","),b.map(f=>f()).join(","));
