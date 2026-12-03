p=[0.5,0.0,1.0];r=[1.0,0.0,2/3];f=[2/3,0.0,0.8];s=[1,1,3]
w=lambda v:sum(a*b for a,b in zip(v,s))/sum(s)
m=lambda v:sum(v)/len(v)
print("weighted",[round(w(v),2) for v in (p,r,f)],"macro",[round(m(v),2) for v in (p,r,f)],"support sum",sum(s))
