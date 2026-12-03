import re
s='<!DOCTYPE HTML PUBLIC "-<!DO/W3C//DTD C 1.0Traitional//E'
m=re.search(r'[\S\s]*',s)
print(len(s), m.span(), m.group(0)==s)
print(repr(m))
print(re.findall(r'[\S\s]*',s)==[s,''])
print(re.search(r'<script>[\S\s]*</script>','a<script>x</script>b').group(0))
print(re.search(r'<script>(.*?)</script>','a<script>x</script>b',re.S).group(1))
print(len(re.findall(r'\S\s','a b')))
