import re
names=["folder/t_01_class.shtml","folder/t_02_class.shtml","folder/t_03_class.shtml","folder/t_10_class.shtml","folder/t_11_class.shtml","folder/t_12_class.shtml","folder/t_23_class.shtml"]
exp=["1","2","3","10","11","12","23"]
pats={"ref":r"t_0*([1-9]\d*)_","V1":r"t_0*([1-9][0-9]*)_","V2":r"t_0*(\d+)_","V4":r"t_([1-9]\d*)_"}
for k,p in pats.items():
    r=[(m.group(1) if (m:=re.search(p,n,re.ASCII)) else None) for n in names]
    print(k,r,"OK" if r==exp else "MISMATCH")
# V3 false claim: 0* matches only a single zero?
m=re.search(r"t_(0*)([1-9]\d*)_","t_007_class",re.ASCII);print("zeros matched:",repr(m.group(1)),"number",m.group(2))
